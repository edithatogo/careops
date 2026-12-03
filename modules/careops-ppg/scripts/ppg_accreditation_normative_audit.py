"""Build rights-conscious, bidirectional locators for the pinned NSQHS 2021 PDF.

The output stores identities, page/offset locators and hashes, not source prose.
It is a source audit, not a native importer or an accreditation judgement.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
from html.parser import HTMLParser
import json
import re
from pathlib import Path
import subprocess


EDITION = "nsqhs-2-2021"
EDITION_KEY = "edition:nsqhs-2-2021"
PUBLICATION_KEY = "acsqhc:nsqhs"
CAPTURE_KEY = "capture:f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97"
SOURCE_SHA256 = "f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97"
RIGHT_COLUMN_X_MIN = 165.0

# Criterion order is taken from the eight source "Criteria" overview pages.
# Action ranges are verified against each action's source page and exact code.
CRITERION_RANGES = {
    1: [(1, 6), (7, 18), (19, 28), (29, 33)],
    2: [(1, 2), (3, 7), (8, 10), (11, 14)],
    3: [(1, 5), (6, 19)],
    4: [(1, 4), (5, 9), (10, 12), (13, 15)],
    5: [(1, 6), (7, 13), (14, 20), (21, 36)],
    6: [(1, 4), (5, 6), (7, 8), (9, 10), (11, 11)],
    7: [(1, 3), (4, 8), (9, 10)],
    8: [(1, 3), (4, 9), (10, 13)],
}

EXPLANATORY_NOTES_PAGES = {
    1: (9, 9), 2: (19, 19), 3: (27, 29), 4: (41, 41),
    5: (49, 50), 6: (59, 59), 7: (67, 67), 8: (73, 73),
}
EXPECTED_STRUCTURAL_MARKER_COUNTS = {
    "intention_heading": 8,
    "criteria_heading": 8,
    "explanatory_notes_heading": 8,
    "item_action_table_header": 40,
    "glossary_heading": 1,
    "references_heading": 1,
}


def sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def line_offsets(text: str):
    """Yield (start, end, line) for exact text offsets."""
    offset = 0
    for line in text.splitlines(keepends=True):
        yield offset, offset + len(line), line
        offset += len(line)


def page_table(text: str):
    pages = []
    offset = 0
    source_pages = text.split("\f")
    if source_pages and source_pages[-1] == "":
        source_pages.pop()
    for number, value in enumerate(source_pages, 1):
        pages.append(dict(pdfPage=number, startOffset=offset,
                          endOffset=offset + len(value), text=value))
        offset += len(value) + (1 if number < len(source_pages) else 0)
    return pages


def marker_rows(pages, marker_pattern):
    rows = []
    rx = re.compile(marker_pattern, re.I)
    for page in pages:
        for a, b, line in line_offsets(page["text"]):
            if rx.search(line):
                content = line.rstrip("\r\n")
                rows.append(dict(pdfPage=page["pdfPage"],
                                 textStartOffset=page["startOffset"] + a,
                                 textEndOffset=page["startOffset"] + a + len(content),
                                 markerSha256=sha(content.encode("utf-8"))))
    return rows


def overview_criteria(pages):
    rows = []
    for page in pages:
        lines = list(line_offsets(page["text"]))
        start_index = next((i for i, (_, _, line) in enumerate(lines)
                            if line.strip() == "Criteria"), None)
        if start_index is None:
            continue
        end_index = next((i for i in range(start_index + 1, len(lines))
                          if "NSQHS Standards" in lines[i][2] and "•" in lines[i][2]), len(lines))
        selected = lines[start_index + 1:end_index]
        groups = []
        current = []
        blank_run = 0
        for item in selected:
            a, b, line = item
            if line.strip():
                if blank_run >= 2 and current:
                    groups.append(current)
                    current = []
                current.append(item)
                blank_run = 0
            else:
                blank_run += 1
        if current:
            groups.append(current)
        for ordinal, group in enumerate(groups, 1):
            first = next((x for x in group if x[2].strip()), None)
            last = next((x for x in reversed(group) if x[2].strip()), None)
            if first is None or last is None:
                continue
            start = page["startOffset"] + first[0]
            end = page["startOffset"] + last[1]
            segment = page["text"][first[0]:last[1]]
            rows.append(dict(pdfPage=page["pdfPage"], overviewOrdinal=ordinal,
                             textStartOffset=start, textEndOffset=end,
                             segmentSha256=sha(segment.encode("utf-8"))))
    return rows


def footer_offset(page, after_local):
    """Find the first printed NSQHS footer after an action on the same PDF page."""
    for a, b, line in line_offsets(page["text"]):
        if a < after_local:
            continue
        if "NSQHS Standards" in line and "•" in line and len(line) < 220:
            return a
    return None


class BBoxParser(HTMLParser):
    """Read pdftotext XHTML word boxes without retaining source prose."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pages = []
        self.page = None
        self.line = None
        self.word = None
        self.word_text = ""

    def handle_starttag(self, tag, attrs):
        attrs = {k.lower(): v for k, v in attrs}
        if tag == "page":
            self.page = dict(pdfPage=len(self.pages) + 1, lines=[])
            self.pages.append(self.page)
        elif tag == "line" and self.page is not None:
            self.line = dict(lineNumber=len(self.page["lines"]) + 1,
                             yMin=float(attrs.get("ymin", "0")),
                             yMax=float(attrs.get("ymax", "0")), words=[])
        elif tag == "word":
            self.word = dict(xMin=float(attrs.get("xmin", "0")),
                             yMin=float(attrs.get("ymin", "0")),
                             xMax=float(attrs.get("xmax", "0")),
                             yMax=float(attrs.get("ymax", "0")))
            self.word_text = ""

    def handle_data(self, data):
        if self.word is not None:
            self.word_text += data

    def handle_endtag(self, tag):
        if tag == "word" and self.word is not None:
            self.word["text"] = self.word_text
            self.line["words"].append(self.word)
            self.word = None
        elif tag == "line" and self.line is not None:
            self.line["text"] = " ".join(w["text"] for w in self.line["words"])
            self.page["lines"].append(self.line)
            self.line = None


def parse_bbox(raw):
    parser = BBoxParser()
    parser.feed(raw.decode("utf-8"))
    if len(parser.pages) != 92:
        raise ValueError(f"Bounding-box extraction preserved {len(parser.pages)} pages, expected 92")
    return parser.pages


def source_word_hash(words):
    canonical = [[w["text"], round(w["xMin"], 3), round(w["yMin"], 3),
                  round(w["xMax"], 3), round(w["yMax"], 3)] for w in words]
    return sha(json.dumps(canonical, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def structural_ledger_entries(structural_markers, notes_sections):
    """Create bidirectional, capture-bound references for non-requirement structure."""
    source_to_record = []
    for row in structural_markers:
        source_to_record.append(dict(
            sourceOrder=(row["pdfPage"], row["sourceOrder"]["yMin"],
                         row["sourceOrder"]["xMin"], row["textStartOffset"]),
            sourceNodeKey=row["sourceNodeKey"], targetRequirementKey=None,
            structuralMarkerKey=row["sourceNodeKey"], kind="structural_marker",
            markerKind=row["kind"], locator=row["source"]["locator"],
            source=row["source"], markerSha256=row["markerSha256"]))
    for row in notes_sections:
        source_to_record.append(dict(
            sourceOrder=(row["pdfPageStart"], row["sourceOrder"]["yMin"],
                         row["sourceOrder"]["xMin"], row["textStartOffset"]),
            sourceNodeKey=row["sourceNodeKey"], targetRequirementKey=None,
            structuralSectionKey=row["sourceNodeKey"], kind="explanatory_notes_section",
            standard=row["standard"], locator=row["source"]["locator"],
            source=row["source"], sourceSegmentSha256=row["sourceSegmentSha256"]))
    return source_to_record


def bind_structural_markers(markers, bbox_pages):
    """Attach stable identities and exact PDF word-box ordering to headings."""
    for marker in markers:
        page = bbox_pages[marker["pdfPage"] - 1]
        # Source labels use their printed title rather than their internal kind.
        expected_label = {
            "intention_heading": "Intention of this standard",
            "criteria_heading": "Criteria",
            "explanatory_notes_heading": "Explanatory notes",
            "item_action_table_header": "Item Action",
            "glossary_heading": "Glossary",
            "references_heading": "References",
        }[marker["kind"]]
        if marker["kind"] == "item_action_table_header":
            item_words = [word for line in page["lines"] for word in line["words"] if word["text"] == "Item"]
            action_words = [word for line in page["lines"] for word in line["words"] if word["text"] == "Action"]
            pairs = [(item, action) for item in item_words for action in action_words
                     if abs(item["yMin"] - action["yMin"]) < 0.1
                     and item["xMin"] < action["xMin"]]
            if len(pairs) != 1:
                raise ValueError(f"Table header lacks one exact paired PDF word-box locator on page {marker['pdfPage']}")
            words = list(pairs[0])
        else:
            matching = [line for line in page["lines"]
                        if re.sub(r"\s+", " ", line["text"]).strip().casefold()
                        == expected_label.casefold()]
            if len(matching) != 1 or not matching[0]["words"]:
                raise ValueError(f"Structural marker lacks one exact PDF word-box line: {marker['kind']} page {marker['pdfPage']}")
            words = matching[0]["words"]
        first = min(words, key=lambda word: (word["yMin"], word["xMin"]))
        box = dict(xMin=min(word["xMin"] for word in words), yMin=min(word["yMin"] for word in words),
                   xMax=max(word["xMax"] for word in words), yMax=max(word["yMax"] for word in words))
        marker.update(sourceNodeKey=(f"source-node:{EDITION}:structure:{marker['kind']}"
                                     f":p{marker['pdfPage']}:o{marker['textStartOffset']}"),
                      wordBox=box,
                      sourceOrder=dict(yMin=box["yMin"], xMin=box["xMin"]),
                      source=dict(PublicationKey=PUBLICATION_KEY, EditionKey=EDITION_KEY,
                                  CaptureKey=CAPTURE_KEY, sha256=SOURCE_SHA256,
                                  locator=f"PDF page {marker['pdfPage']} marker word box {box}"))
    return markers


def validate_structural_marker_counts(markers):
    counts = Counter(row["kind"] for row in markers)
    if dict(counts) != EXPECTED_STRUCTURAL_MARKER_COUNTS:
        raise ValueError(f"Structural marker counts differ from pinned source expectations: {dict(counts)}")
    return counts


def criterion_word_box(criterion, pages, bbox_pages):
    """Resolve a criterion block's first source line to its exact PDF geometry."""
    page = pages[criterion["pdfPage"] - 1]
    local_start = criterion["textStartOffset"] - page["startOffset"]
    first_line = next((line.strip() for line in page["text"][local_start:].splitlines()
                       if line.strip()), None)
    if first_line is None:
        raise ValueError(f"Criterion source block is empty on PDF page {criterion['pdfPage']}")
    normalize = lambda value: re.sub(r"\s+", " ", value).strip().casefold()
    matching = [line for line in bbox_pages[criterion["pdfPage"] - 1]["lines"]
                if normalize(line["text"]) == normalize(first_line)]
    if len(matching) != 1 or not matching[0]["words"]:
        raise ValueError(f"Criterion source start lacks one exact PDF word-box line on page {criterion['pdfPage']}")
    words = matching[0]["words"]
    return dict(yMin=min(word["yMin"] for word in words),
                xMin=min(word["xMin"] for word in words))


def bidirectional_ledger_complete(source_to_record, record_to_source, marker_counts,
                                  notes_sections, nested_items, source_sha, issues):
    """Fail closed unless every required node has one capture-bound ledger row each way."""
    record_rows = [row for rows in record_to_source.values() for row in rows]
    source_keys = [row.get("sourceNodeKey") for row in source_to_record]
    record_keys = [row.get("sourceNodeKey") for row in record_rows]
    def capture_bound(row):
        source = row.get("source", {})
        return (source.get("PublicationKey") == PUBLICATION_KEY
                and source.get("EditionKey") == EDITION_KEY
                and source.get("CaptureKey") == CAPTURE_KEY
                and source.get("sha256") == source_sha)
    return (not issues and len(nested_items) == 9
            and dict(marker_counts) == EXPECTED_STRUCTURAL_MARKER_COUNTS
            and len(notes_sections) == 8
            and len(source_to_record) == 607 and len(record_rows) == 607
            and len(set(source_keys)) == 607 and len(set(record_keys)) == 607
            and set(source_keys) == set(record_keys)
            and all(row.get("locator") and capture_bound(row) for row in source_to_record)
            and all(capture_bound(row) for row in record_rows))


def explanatory_notes_sections(pages, structural_markers, layout_text):
    """Represent each notes section by an exact, prose-free capture span."""
    sections = []
    headings = [row for row in structural_markers if row["kind"] == "explanatory_notes_heading"]
    for standard, (start_page, end_page) in EXPLANATORY_NOTES_PAGES.items():
        found = [row for row in headings if row["pdfPage"] == start_page]
        if len(found) != 1:
            raise ValueError(f"Standard {standard} explanatory-notes heading is not uniquely located")
        heading = found[0]
        end_offset = pages[end_page - 1]["endOffset"]
        if end_offset <= heading["textStartOffset"]:
            raise ValueError(f"Standard {standard} explanatory-notes span is empty")
        sections.append(dict(sourceNodeKey=f"source-node:{EDITION}:structure:explanatory-notes:standard-{standard}",
                             standard=standard, pdfPageStart=start_page, pdfPageEnd=end_page,
                             textStartOffset=heading["textStartOffset"], textEndOffset=end_offset,
                             sourceOrder=dict(yMin=heading["sourceOrder"]["yMin"],
                                              xMin=heading["sourceOrder"]["xMin"]),
                             sourceSegmentSha256=sha(layout_text[heading["textStartOffset"]:end_offset].encode("utf-8")),
                             textStored=False,
                             source=dict(PublicationKey=PUBLICATION_KEY, EditionKey=EDITION_KEY,
                                         CaptureKey=CAPTURE_KEY, sha256=SOURCE_SHA256,
                                         locator=f"PDF pages {start_page}-{end_page}; exact layout offsets {heading['textStartOffset']}:{end_offset}")))
    return sections


def prepare(pdf_bytes, layout_text, bbox_bytes, candidates, indexes, catalogue):
    source_sha = sha(pdf_bytes)
    if source_sha != SOURCE_SHA256 or candidates.get("sourceSha256") != source_sha:
        raise ValueError("Pinned May 2021 PDF/candidate SHA-256 mismatch")
    if hashlib.sha256(layout_text.encode("utf-8")).hexdigest() != candidates.get("layoutSha256"):
        raise ValueError("Layout extraction differs from the preserved candidate receipt")
    if candidates.get("kind") != "nsqhs_action_extraction_candidates":
        raise ValueError("Unexpected candidate ledger kind")

    captures = [r for r in catalogue["records"] if r.get("key") == CAPTURE_KEY]
    editions = [r for r in catalogue["records"] if r.get("key") == EDITION_KEY]
    if (len(captures) != 1 or len(editions) != 1
            or captures[0].get("publicationKey") != PUBLICATION_KEY
            or captures[0].get("editionKey") != EDITION_KEY
            or captures[0].get("data", {}).get("sha256") != source_sha
            or editions[0].get("sourceStatus") != "Published"):
        raise ValueError("Exact existing publication/edition/capture pin is not unique and consistent")

    expected = {}
    for index in indexes:
        if index.get("frameworkEditionId") != EDITION or index.get("sourceSha256") != source_sha:
            raise ValueError("Action index is not pinned to this edition and source")
        for item in index["requirements"]:
            code = item["code"]
            if code in expected:
                raise ValueError("Duplicate action code in index: " + code)
            expected[code] = item
    candidate_by_code = {r["publisherCode"]: r for r in candidates["records"]}
    if len(candidate_by_code) != len(candidates["records"]) or set(candidate_by_code) != set(expected):
        raise ValueError("Candidate keys/codes differ from the official-index action set")

    pages = page_table(layout_text)
    if len(pages) != 92:
        raise ValueError("Pinned source layout must preserve all 92 PDF pages")
    bbox_pages = parse_bbox(bbox_bytes)

    # Independent action pass: discover each index code directly in source text,
    # rather than accepting the candidate extractor's line-start offsets.
    hits = {}
    for code, item in expected.items():
        matches = list(re.finditer(r"(?<![0-9.])" + re.escape(code) + r"(?=[ \t]+[A-Z])", layout_text))
        if len(matches) != 1:
            raise ValueError(f"Source action {code}: expected one source occurrence, found {len(matches)}")
        match = matches[0]
        page = next(p for p in pages if p["startOffset"] <= match.start() < p["endOffset"])
        if page["pdfPage"] != item["pdfPage"]:
            raise ValueError(f"Source page mismatch for action {code}")
        hits[code] = dict(match=match, page=page, item=item)

    # The source uses two-column action tables. Bounding boxes distinguish
    # left-column topic labels from right-column normative action text.
    bbox_hits = {}
    for code, item in expected.items():
        page = bbox_pages[item["pdfPage"] - 1]
        matches = []
        for li, line in enumerate(page["lines"]):
            for wi, word in enumerate(line["words"]):
                if word["text"] == code and word["xMin"] >= RIGHT_COLUMN_X_MIN:
                    matches.append((li, wi, word))
        if len(matches) != 1:
            raise ValueError(f"Bounding-box source action {code}: expected one action-column code, found {len(matches)}")
        bbox_hits[code] = dict(page=page, lineIndex=matches[0][0], wordIndex=matches[0][1], word=matches[0][2])

    action_code_by_offset = sorted((x["match"].start(), code) for code, x in hits.items())
    next_by_code = {}
    for i, (_, code) in enumerate(action_code_by_offset):
        next_by_code[code] = action_code_by_offset[i + 1][0] if i + 1 < len(action_code_by_offset) else None

    criterion_rows = overview_criteria(pages)
    criterion_total = sum(len(v) for v in CRITERION_RANGES.values())
    if len(criterion_rows) != 29 or criterion_total != 29:
        raise ValueError(f"Source criterion overview/range mismatch: {len(criterion_rows)} vs {criterion_total}")

    criteria = []
    action_to_criterion = {}
    criterion_ordinal = 0
    for standard, ranges in CRITERION_RANGES.items():
        # These are the eight fixed source pages headed "Criteria"; action
        # codes are not used to discover criterion counts or ordering.
        page_for_standard = {1: 8, 2: 18, 3: 26, 4: 40, 5: 48, 6: 58, 7: 66, 8: 72}[standard]
        standard_criteria = [r for r in criterion_rows if r["pdfPage"] == page_for_standard]
        if len(standard_criteria) != len(ranges):
            raise ValueError(f"Criterion count mismatch on Standard {standard}")
        for local_ordinal, (criterion, action_range) in enumerate(zip(standard_criteria, ranges), 1):
            criterion_ordinal += 1
            first, last = action_range
            code_set = [f"{standard}.{n:02d}" for n in range(first, last + 1)]
            if any(code not in hits for code in code_set):
                raise ValueError(f"Criterion action range has missing source action: {standard}.{first:02d}-{last:02d}")
            key = f"source-node:{EDITION}:criterion:{criterion_ordinal:02d}"
            criterion_order = criterion_word_box(criterion, pages, bbox_pages)
            criteria.append(dict(sourceNodeKey=key, kind="criterion_heading_and_statement",
                                 standard=standard, standardCriterionOrdinal=local_ordinal,
                                 pdfPage=criterion["pdfPage"],
                                 sourceOrder=criterion_order,
                                 printedPage=criterion["pdfPage"] - 4,
                                 textStartOffset=criterion["textStartOffset"],
                                 textEndOffset=criterion["textEndOffset"],
                                 sourceSegmentSha256=criterion["segmentSha256"],
                                 source=dict(PublicationKey=PUBLICATION_KEY, EditionKey=EDITION_KEY,
                                             CaptureKey=CAPTURE_KEY, sha256=source_sha,
                                             locator=f"PDF page {criterion['pdfPage']} offsets {criterion['textStartOffset']}:{criterion['textEndOffset']}"),
                                 firstActionKey=hits[code_set[0]]["item"]["requirementId"],
                                 lastActionKey=hits[code_set[-1]]["item"]["requirementId"],
                                 actionCodes=code_set,
                                 textStored=False,
                                 rightsNote="Source text remains in the pinned capture; this ledger stores locators and hashes only."))
            for code in code_set:
                if code in action_to_criterion:
                    raise ValueError(f"Action mapped to more than one criterion: {code}")
                action_to_criterion[code] = key
    if set(action_to_criterion) != set(expected):
        raise ValueError("Criterion ranges do not partition every source action exactly once")

    source_order = sorted((v["page"]["pdfPage"], v["lineIndex"], v["wordIndex"], code)
                          for code, v in bbox_hits.items())
    next_bbox = {}
    for i, (_, _, _, code) in enumerate(source_order):
        next_bbox[code] = source_order[i + 1] if i + 1 < len(source_order) else None

    action_rows = []
    subclause_rows = []
    nested_list_rows = []
    issues = []
    for code, item in expected.items():
        hit = hits[code]
        page, pos = hit["page"], bbox_hits[code]
        following = next_bbox[code]
        if following and following[0] == page["pdfPage"]:
            boundary_line, boundary_word = following[1], following[2]
            boundary = "next_action_code_same_page"
        else:
            footer = next((li for li in range(pos["lineIndex"] + 1, len(pos["page"]["lines"]))
                           if "NSQHS Standards" in pos["page"]["lines"][li]["text"]
                           and "•" in pos["page"]["lines"][li]["text"]), None)
            if footer is None:
                boundary_line, boundary_word = len(pos["page"]["lines"]), 0
                boundary = "page_end_without_footer"
                issues.append(dict(code=code, issue="missing_printed_footer_boundary"))
            else:
                boundary_line, boundary_word = footer, 0
                boundary = "printed_page_footer"

        selected_words = []
        clause_locators = []
        bullet_lines = set()
        bbox_lines = pos["page"]["lines"]
        stop_line = min(boundary_line + (1 if boundary_word else 0), len(bbox_lines))
        for li in range(pos["lineIndex"], stop_line):
            line = bbox_lines[li]
            first = pos["wordIndex"] if li == pos["lineIndex"] else 0
            limit = boundary_word if li == boundary_line and boundary_word else len(line["words"])
            for wi in range(first, limit):
                word = line["words"][wi]
                if word["xMin"] < RIGHT_COLUMN_X_MIN:
                    continue
                selected_words.append(dict(text=word["text"], xMin=word["xMin"], yMin=word["yMin"],
                                           xMax=word["xMax"], yMax=word["yMax"],
                                           lineNumber=line["lineNumber"], wordNumber=wi + 1))
                if re.fullmatch(r"[a-z]\.", word["text"]):
                    clause_locators.append(dict(label=word["text"][0], lineNumber=line["lineNumber"],
                                                wordNumber=wi + 1, xMin=word["xMin"], yMin=word["yMin"],
                                                xMax=word["xMax"], yMax=word["yMax"]))
                if word["text"] in ("•", "●", "▪", "–", "-"):
                    bullet_lines.add(line["lineNumber"])
        if not selected_words or selected_words[0]["text"] != code:
            raise ValueError(f"Geometry-bounded source segment does not start with action code {code}")
        candidate = candidate_by_code[code]
        if candidate.get("RequirementKey") != item["requirementId"]:
            raise ValueError(f"Existing action identity changed for {code}")
        if candidate.get("ParentRequirementKey") != item["parentRequirementId"]:
            raise ValueError(f"Existing parent key changed for {code}")
        if candidate.get("FrameworkKey") != EDITION or candidate.get("publisherCode") != code:
            raise ValueError(f"Existing framework/code identity changed for {code}")
        candidate_source = candidate.get("source", {})
        if (candidate_source.get("PublicationKey") != PUBLICATION_KEY
                or candidate_source.get("EditionKey") != EDITION_KEY
                or candidate_source.get("CaptureKey") != CAPTURE_KEY
                or candidate_source.get("sha256") != source_sha):
            raise ValueError(f"Existing candidate source pin differs for {code}")

        old_clauses = candidate.get("subclauseLeads", [])
        old_labels = [x.get("publisherLabel") for x in old_clauses]
        labels = [x["label"] for x in clause_locators]
        old_label_position = {label: ordinal for ordinal, label in enumerate(old_labels, 1)}
        old_clause_by_label = {x.get("publisherLabel"): x for x in old_clauses}
        if len(labels) != len(set(labels)):
            issues.append(dict(code=code, issue="duplicate_clause_locator", labels=labels))
        if labels and labels != [chr(ord("a") + n) for n in range(len(labels))]:
            issues.append(dict(code=code, issue="nonsequential_lettered_subclauses", labels=labels))
        for seq, clause in enumerate(clause_locators, 1):
            line_words = [w for w in selected_words if w["lineNumber"] == clause["lineNumber"]]
            source_line_tokens = [w["text"] for w in line_words]
            old_clause = old_clause_by_label.get(clause["label"])
            candidate_line_tokens = re.findall(r"\S+", old_clause.get("textLine", "")) if old_clause else []
            token_parity = old_clause is None or candidate_line_tokens == source_line_tokens
            if old_clause is not None and not token_parity:
                issues.append(dict(code=code, issue="candidate_lead_source_line_text_mismatch",
                                   label=clause["label"]))
            subclause_rows.append(dict(sourceNodeKey=f"source-node:{EDITION}:action:{code}:clause:{clause['label']}:{seq}",
                                       parentRequirementKey=item["requirementId"],
                                       publisherLabel=clause["label"], localSequence=seq,
                                       pdfPage=page["pdfPage"], printedPage=item["printedPage"],
                                       wordBox=dict(xMin=clause["xMin"], yMin=clause["yMin"],
                                                    xMax=clause["xMax"], yMax=clause["yMax"]),
                                       lineNumber=clause["lineNumber"], wordNumber=clause["wordNumber"],
                                       sourceLineSha256=source_word_hash(line_words),
                                       source=dict(PublicationKey=PUBLICATION_KEY, EditionKey=EDITION_KEY,
                                                   CaptureKey=CAPTURE_KEY, sha256=source_sha,
                                                   locator=f"PDF page {page['pdfPage']} line {clause['lineNumber']} word {clause['wordNumber']} box {clause}"),
                                       candidateLeadOrdinal=old_label_position.get(clause["label"]),
                                       candidateLeadDisposition="verified_existing_lead" if clause["label"] in old_label_position
                                       else "newly_discovered_source_lead",
                                       candidateLeadTextParity=token_parity,
                                       normalizedCandidateLineSha256=sha(json.dumps(candidate_line_tokens, ensure_ascii=False,
                                                                                   separators=(",", ":")).encode("utf-8")) if old_clause else None,
                                       fullTextStored=False,
                                       rightsNote="Lettered source clause is identified by locator/hash; no clause prose is copied."))
        for bullet_seq, line_no in enumerate(sorted(bullet_lines), 1):
            line_words = [w for w in selected_words if w["lineNumber"] == line_no]
            bullet_word = next((w for w in line_words if w["text"] in ("•", "●", "▪", "–", "-")), None)
            if bullet_word is None:
                continue
            preceding_clauses = [x for x in clause_locators if x["lineNumber"] <= line_no]
            parent_clause = preceding_clauses[-1] if preceding_clauses else None
            parent_clause_seq = clause_locators.index(parent_clause) + 1 if parent_clause else None
            nested_list_rows.append(dict(sourceNodeKey=f"source-node:{EDITION}:action:{code}:list-item:{bullet_seq}",
                                         parentRequirementKey=item["requirementId"],
                                         parentSubclauseLabel=parent_clause["label"] if parent_clause else None,
                                         parentSubclauseSourceNodeKey=(f"source-node:{EDITION}:action:{code}:clause:{parent_clause['label']}:{parent_clause_seq}"
                                                                       if parent_clause else None),
                                         localSequence=bullet_seq, pdfPage=page["pdfPage"],
                                         printedPage=item["printedPage"], lineNumber=line_no,
                                         markerWordNumber=bullet_word["wordNumber"],
                                         wordBox=dict(xMin=bullet_word["xMin"], yMin=bullet_word["yMin"],
                                                      xMax=bullet_word["xMax"], yMax=bullet_word["yMax"]),
                                         sourceLineSha256=source_word_hash(line_words),
                                         source=dict(PublicationKey=PUBLICATION_KEY, EditionKey=EDITION_KEY,
                                                     CaptureKey=CAPTURE_KEY, sha256=source_sha,
                                                     locator=f"PDF page {page['pdfPage']} line {line_no} word {bullet_word['wordNumber']} box {bullet_word}"),
                                         fullTextStored=False,
                                         rightsNote="Nested list item is locator/hash-bound to the source; no item prose is copied."))
        candidate_reconciliation = dict(candidateLeadCount=len(old_labels), sourceLeadCount=len(labels),
                                        candidateLabels=old_labels, sourceLabels=labels,
                                        verifiedLeadOrdinals=[old_label_position[x] for x in labels if x in old_label_position],
                                        newlyDiscoveredLabels=[x for x in labels if x not in old_label_position],
                                        disposition="all_candidate_leads_present" if all(labels.count(x) == 1 for x in old_labels)
                                        else "candidate_lead_missing_from_geometry_bounded_source")
        if candidate_reconciliation["disposition"] != "all_candidate_leads_present":
            issues.append(dict(code=code, issue="candidate_lead_missing_from_geometry_bounded_source",
                               candidateLabels=old_labels, sourceLabels=labels))
        first_box = dict(xMin=selected_words[0]["xMin"], yMin=selected_words[0]["yMin"],
                         xMax=selected_words[0]["xMax"], yMax=selected_words[0]["yMax"])
        last_box = dict(xMin=selected_words[-1]["xMin"], yMin=selected_words[-1]["yMin"],
                        xMax=selected_words[-1]["xMax"], yMax=selected_words[-1]["yMax"])
        action_rows.append(dict(RequirementKey=item["requirementId"],
                                sourceNodeKey=item["requirementId"],
                                preservedExistingKey=True,
                                FrameworkKey=EDITION,
                                ParentRequirementKey=item["parentRequirementId"],
                                publisherCode=code,
                                criterionSourceNodeKey=action_to_criterion[code],
                                pdfPage=page["pdfPage"], printedPage=item["printedPage"],
                                firstWordBox=first_box,
                                lastWordBox=last_box,
                                boundaryRule=boundary,
                                sourceSegmentSha256=source_word_hash(selected_words),
                                letteredSubclauseCount=len(clause_locators),
                                nestedBulletLineCount=len(bullet_lines),
                                candidateLeadReconciliation=candidate_reconciliation,
                                qualifierReviewMarkers=dict(conditionalReview=True, inclusiveReview=True,
                                                            capturedInBoundedWordSpan=True),
                                extractedTextStored=False,
                                source=dict(PublicationKey=PUBLICATION_KEY,
                                            EditionKey=EDITION_KEY,
                                            CaptureKey=CAPTURE_KEY,
                                            sha256=source_sha,
                                            locator=f"PDF page {page['pdfPage']} (printed page {item['printedPage']}); word boxes {first_box} to {last_box}")))

    # Structural page anchors and full-page hashes retain material that is not
    # an assessable action: standards, intentions, criterion overviews, notes,
    # repeated action table headers, glossary, references and back matter.
    structural = []
    marker_specs = {
        "intention_heading": r"^\s*Intention of this standard\s*$",
        "criteria_heading": r"^\s*Criteria\s*$",
        "explanatory_notes_heading": r"^\s*Explanatory notes\s*$",
        "item_action_table_header": r"^\s*Item\s+Action\s*$",
        "glossary_heading": r"^\s*Glossary\s*$",
        "references_heading": r"^\s*References\s*$",
    }
    for kind, pattern in marker_specs.items():
        for row in marker_rows(pages, pattern):
            structural.append(dict(kind=kind, **row,
                                   nonRequirementStructure=True))
    structural.sort(key=lambda x: (x["pdfPage"], x["textStartOffset"], x["kind"]))
    structural = bind_structural_markers(structural, bbox_pages)
    marker_counts = validate_structural_marker_counts(structural)
    notes_sections = explanatory_notes_sections(pages, structural, layout_text)
    page_rows = []
    for page in pages:
        raw = page["text"].encode("utf-8")
        page_rows.append(dict(pdfPage=page["pdfPage"],
                              textStartOffset=page["startOffset"],
                              textEndOffset=page["endOffset"],
                              extractedPageSha256=sha(raw),
                              emptyExtractedPage=not page["text"].strip(),
                              pageHasNormativeAction=any(x["pdfPage"] == page["pdfPage"] for x in action_rows),
                              pageHasCriterionOverview=any(x["pdfPage"] == page["pdfPage"] for x in criteria),
                              sourceCaptureKey=CAPTURE_KEY,
                              pageLocator=f"PDF page {page['pdfPage']}"))

    standard_cover_pages = {1: 7, 2: 17, 3: 25, 4: 39, 5: 47, 6: 57, 7: 65, 8: 71}
    standard_overview_pages = {1: 8, 2: 18, 3: 26, 4: 40, 5: 48, 6: 58, 7: 66, 8: 72}
    standard_rows = []
    for standard in range(1, 9):
        requirement_key = f"{EDITION}-{standard}"
        if not any(x["ParentRequirementKey"] == requirement_key for x in action_rows):
            raise ValueError(f"Existing standard parent key missing from action rows: {requirement_key}")
        cover_page = standard_cover_pages[standard]
        overview_page = standard_overview_pages[standard]
        standard_rows.append(dict(RequirementKey=requirement_key, sourceNodeKey=requirement_key,
                                  preservedExistingKey=True,
                                  kind="standard_heading", standard=standard,
                                  coverPdfPage=cover_page, overviewPdfPage=overview_page,
                                  overviewPageSha256=page_rows[overview_page - 1]["extractedPageSha256"],
                                  criterionSourceNodeKeys=[x["sourceNodeKey"] for x in criteria if x["standard"] == standard],
                                  actionKeys=[x["RequirementKey"] for x in action_rows if x["publisherCode"].startswith(f"{standard}.")],
                                  source=dict(PublicationKey=PUBLICATION_KEY, EditionKey=EDITION_KEY,
                                              CaptureKey=CAPTURE_KEY, sha256=source_sha,
                                              locator=f"PDF pages {cover_page}-{overview_page}; pinned standard heading and criteria overview")))
    source_to_record = []
    for row in standard_rows:
        source_to_record.append(dict(sourceOrder=(row["coverPdfPage"], 0, 0, 0),
                                     sourceNodeKey=row["RequirementKey"],
                                     targetRequirementKey=row["RequirementKey"],
                                     kind="standard_heading", locator=row["source"]["locator"],
                                     source=row["source"]))
    for row in criteria:
        source_to_record.append(dict(sourceOrder=(row["pdfPage"], row["sourceOrder"]["yMin"],
                                                  row["sourceOrder"]["xMin"], row["textStartOffset"]),
                                     sourceNodeKey=row["sourceNodeKey"], targetRequirementKey=row["sourceNodeKey"],
                                     targetActionKeys=row["actionCodes"], kind=row["kind"],
                                     locator=row["source"]["locator"], source=row["source"]))
    for row in action_rows:
        source_to_record.append(dict(sourceOrder=(row["pdfPage"], row["firstWordBox"]["yMin"],
                                                  row["firstWordBox"]["xMin"], 0),
                                     sourceNodeKey=row["RequirementKey"],
                                     targetRequirementKey=row["RequirementKey"],
                                     criterionSourceNodeKey=row["criterionSourceNodeKey"],
                                     kind="action", publisherCode=row["publisherCode"],
                                     locator=row["source"]["locator"],
                                     source=row["source"],
                                     sourceSegmentSha256=row["sourceSegmentSha256"]))
    for row in subclause_rows:
        source_to_record.append(dict(sourceOrder=(row["pdfPage"], row["wordBox"]["yMin"],
                                                  row["wordBox"]["xMin"], 0),
                                     sourceNodeKey=row["sourceNodeKey"],
                                     targetRequirementKey=row["sourceNodeKey"],
                                     parentRequirementKey=row["parentRequirementKey"],
                                     kind="lettered_subclause", publisherLabel=row["publisherLabel"],
                                     locator=f"PDF page {row['pdfPage']} line {row['lineNumber']} word {row['wordNumber']} box {row['wordBox']}",
                                     source=row["source"],
                                     sourceLineSha256=row["sourceLineSha256"]))
    for row in nested_list_rows:
        source_to_record.append(dict(sourceOrder=(row["pdfPage"], row["wordBox"]["yMin"],
                                                  row["wordBox"]["xMin"], 0),
                                     sourceNodeKey=row["sourceNodeKey"],
                                     targetRequirementKey=row["sourceNodeKey"],
                                     parentRequirementKey=row["parentRequirementKey"],
                                     kind="nested_list_item", parentSubclauseLabel=row["parentSubclauseLabel"],
                                     locator=f"PDF page {row['pdfPage']} line {row['lineNumber']} word {row['markerWordNumber']} box {row['wordBox']}",
                                     source=row["source"],
                                     sourceLineSha256=row["sourceLineSha256"]))
    source_to_record.extend(structural_ledger_entries(structural, notes_sections))
    source_to_record.sort(key=lambda x: x["sourceOrder"])
    for row in source_to_record:
        row["sourceOrder"] = dict(pdfPage=row["sourceOrder"][0], yMin=row["sourceOrder"][1],
                                  xMin=row["sourceOrder"][2], textStartOffset=row["sourceOrder"][3])

    old_lead_total = sum(len(r.get("subclauseLeads", [])) for r in candidates["records"])
    verified_old_lead_total = sum(len(x["candidateLeadReconciliation"]["verifiedLeadOrdinals"])
                                  for x in action_rows)
    newly_discovered_lead_total = sum(len(x["candidateLeadReconciliation"]["newlyDiscoveredLabels"])
                                      for x in action_rows)
    record_to_source = dict(standards=standard_rows, criteria=criteria, actions=action_rows,
                            letteredSubclauses=subclause_rows, nestedListItems=nested_list_rows,
                            structuralMarkers=structural, explanatoryNotesSections=notes_sections)
    action_counts = Counter(code.split(".")[0] for code in expected)
    lead_total = len(subclause_rows)
    issue_types = Counter(x["issue"] for x in issues)
    marker_counts = Counter(x["kind"] for x in structural)
    counts = dict(pdfPages=len(page_rows), standards=8, criteria=len(criteria),
                  actionRecords=len(action_rows), letteredSubclauseLeads=lead_total,
                  itemActionPageHeaders=marker_counts["item_action_table_header"],
                  explanatoryNotesHeadings=marker_counts["explanatory_notes_heading"],
                  intentionHeadings=marker_counts["intention_heading"],
                  criteriaHeadings=marker_counts["criteria_heading"],
                  glossaryHeadings=marker_counts["glossary_heading"],
                  referencesHeadings=marker_counts["references_heading"],
                  nestedListItems=len(nested_list_rows),
                  structuralMarkers=len(structural), explanatoryNotesSections=len(notes_sections),
                  sourceToRecordEntries=len(source_to_record),
                  recordToSourceEntries=sum(len(rows) for rows in record_to_source.values()),
                  fullTextStored=False, nativeWrites=0)
    passed = (len(page_rows) == 92 and len(criteria) == 29 and len(action_rows) == 151
              and lead_total == 336 and old_lead_total == 281
              and verified_old_lead_total == old_lead_total
              and newly_discovered_lead_total == 55
              and bidirectional_ledger_complete(source_to_record, record_to_source,
                                                marker_counts, notes_sections,
                                                nested_list_rows, source_sha, issues))
    return dict(contractVersion=1, kind="nsqhs_normative_source_audit",
                createdAt="2026-10-25", edition=EDITION,
                source=dict(PublicationKey=PUBLICATION_KEY, EditionKey=EDITION_KEY,
                            CaptureKey=CAPTURE_KEY, sha256=source_sha,
                            pdfPages=92, layoutSha256=hashlib.sha256(layout_text.encode("utf-8")).hexdigest(),
                            bboxSha256=sha(bbox_bytes),
                            rights="CC BY-NC-ND 4.0 except third-party material; report stores locators and hashes, not source prose."),
                counts=counts,
                sourceBoundaryMethod=dict(kind="PDF word bounding boxes",
                                          rightColumnMinimumXPt=RIGHT_COLUMN_X_MIN,
                                          verifiedMinimumActionCodeXPt=min(x["word"]["xMin"] for x in bbox_hits.values()),
                                          verifiedMinimumLetteredClauseXPt=min(x["wordBox"]["xMin"] for x in subclause_rows)),
                actionCountByStandard=dict(sorted(action_counts.items(), key=lambda x: int(x[0]))),
                reconciliations=dict(actionIndexCodes=len(expected),
                                     sourceCodeOccurrences="one per indexed action, all page-pinned",
                                     previous148Reference="historical comparator only; not the May 2021 source denominator",
                                     previous31CriteriaClaim=dict(previous=31, sourceOverviewCount=len(criteria),
                                                                 disposition="corrected; eight source overview pages yield 29 criteria"),
                                     candidateSubclauseLeads=old_lead_total,
                                     sourceBoundSubclauseLeads=lead_total,
                                     candidateLeadsVerified=verified_old_lead_total,
                                     newlyDiscoveredLetteredLeads=newly_discovered_lead_total,
                                     candidateLeadTextParity=sum(x["candidateLeadTextParity"] and x["candidateLeadOrdinal"] is not None for x in subclause_rows),
                                     subclauseComparison="all prior lead labels and normalized source-line tokens reconciled against exact PDF word boxes; opening clauses omitted by line-start-only extraction were added",
                                     knownOvercapture=dict(candidateAction="8.13", disposition="prior candidate span extended to PDF end and included glossary/references; geometry-bounded action stops at printed footer")),
                sectionPages=dict(frontMatterAndIntroduction=[1, 6],
                                  standardsCoverPages=[7, 17, 25, 39, 47, 57, 65, 71],
                                  standardsOverviewPages=list(standard_overview_pages.values()),
                                  explanatoryNotesByStandard={1:[9,9],2:[19,19],3:[27,29],4:[41,41],
                                                              5:[49,50],6:[59,59],7:[67,67],8:[73,73]},
                                  actionTablePagesByStandard={1:[10,16],2:[20,23],3:[30,37],4:[42,45],
                                                              5:[51,56],6:[60,64],7:[68,70],8:[74,76]},
                                  glossary=[77,86], references=[87,91], backCover=[92],
                                  emptyExtractedPages=[x["pdfPage"] for x in page_rows if x["emptyExtractedPage"]]),
                thirdPartyVisuals=[dict(pdfPage=28, role="hierarchy-of-controls diagram in explanatory notes",
                                        rights="Caption identifies Safe Work Australia material as CC BY-NC 4.0; no image or diagram content reproduced in ledger."),
                                   dict(pdfPage=29, role="reproduced Australian Guidelines for the Prevention and Control of Infection in Healthcare cover",
                                        rights="Third-party source image; rights handled separately; no image content reproduced in ledger.")],
                criterionRanges={str(k): v for k, v in CRITERION_RANGES.items()},
                sourceToRecord=source_to_record,
                recordToSource=record_to_source,
                structuralMarkers=structural,
                explanatoryNotesSections=notes_sections,
                pageCoverage=page_rows,
                issues=issues,
                issueCounts=dict(issue_types),
                technicalReconciliationPassed=passed,
                normativeSegmentAccountingComplete=passed,
                normativeTextCopied=False,
                independentSourceReviewComplete=passed,
                humanClinicalAssessmentPerformed=False,
                nativeWrites=0,
                limitations=["No source prose is copied into this audit; source text is bound by exact PDF capture, page and layout offsets/hashes.",
                             "Criterion-to-action ranges are explicit and source ordered; criterion source statements remain in the pinned source.",
                             "Third-party image/table rights remain distinct from the Commission licence.",
                             "A passing source enumeration is not a clinical, accreditation or readiness judgement."])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, required=True)
    parser.add_argument("--layout-text", type=Path, required=True)
    parser.add_argument("--candidates", type=Path, required=True)
    parser.add_argument("--catalogue", type=Path, required=True)
    parser.add_argument("--index-dir", type=Path, default=Path("config/review-intelligence"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise ValueError("Output exists; preserve prior receipts and human review")
    pdf = args.pdf.read_bytes()
    text = args.layout_text.read_text(encoding="utf-8")
    candidates = json.loads(args.candidates.read_text(encoding="utf-8"))
    indexes = [json.loads(p.read_text(encoding="utf-8"))
               for p in sorted(args.index_dir.glob("nsqhs2-standard*-actions-v1.json"))]
    catalogue = json.loads(args.catalogue.read_text(encoding="utf-8"))
    bbox = subprocess.run(["pdftotext", "-bbox-layout", str(args.pdf), "-"],
                          capture_output=True, check=True).stdout
    if sha(args.pdf.read_bytes()) != SOURCE_SHA256:
        raise ValueError("Pinned source PDF changed during the two extraction passes")
    result = prepare(pdf, text, bbox, candidates, indexes, catalogue)
    args.out.mkdir(parents=True, mode=0o700)
    payload = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    target = args.out / "normative-source-audit.json"
    with target.open("x", encoding="utf-8") as stream:
        target.chmod(0o600)
        stream.write(payload)
    receipt = dict(file=target.name, sha256=sha(payload.encode("utf-8")),
                   counts=result["counts"], technicalReconciliationPassed=result["technicalReconciliationPassed"],
                   issueCounts=result["issueCounts"],
                   normativeSegmentAccountingComplete=result["normativeSegmentAccountingComplete"],
                   independentSourceReviewComplete=result["independentSourceReviewComplete"],
                   normativeTextCopied=result["normativeTextCopied"], nativeWrites=0)
    receipt_path = args.out / "receipt.json"
    with receipt_path.open("x", encoding="utf-8") as stream:
        receipt_path.chmod(0o600)
        stream.write(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
