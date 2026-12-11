"""Supplement literal retrieval with explicit document-name cues; never assess."""
from __future__ import annotations
import hashlib
import re
from scripts.ppg_catalogue_relationships import digest, tokens, unique

STOP = {'procedure', 'guideline', 'protocol', 'of', 'and', 'the', 'for', 'by',
        'to', 'in', 'as', 'per', 'see', 'also'}
LOCAL_PATTERNS = [
    ('local-quoted', r'\s+(?:procedure|protocol|guideline)s?\s*[:–—-]?\s*[“"](?P<title>[^”"]{5,350})[”"]'),
    ('local-named', r'\s+(?:procedure|protocol|guideline)s?\s*[:–—-]?\s*(?P<title>[^\n\f]{5,250})'),
    ('local-suffixed', r'\s+(?P<title>[^\n\f]{4,150}?(?:guideline|procedure|protocol)s?[^\n\f]{0,80})'),
]
OPERATIVE_PATTERN = re.compile(
    r'\b(?:as\s+per|refer\s+to|see\s+also)\s+(?P<title>[^\n\f]{4,150}?(?:guideline|procedure|protocol)s?)\b',
    re.I,
)


def words(text, stop):
    folded={w[:-1] if len(w)>4 and w.endswith('s') else w for w,_,_ in tokens(text) if not w.isdigit()}
    return folded - stop


def citation_cues(catalogue, source, *, publisher_aliases=()):
    if any(not isinstance(alias, str) or not re.fullmatch(r'[A-Za-z0-9]{2,32}', alias)
           for alias in publisher_aliases):
        raise ValueError('Publisher aliases must be exact alphanumeric labels')
    local_patterns = []
    if publisher_aliases:
        prefix = r'\b(?:' + '|'.join(re.escape(alias) for alias in publisher_aliases) + ')'
        local_patterns = [(method, re.compile(prefix + pattern, re.I))
                          for method, pattern in LOCAL_PATTERNS]
    patterns = [*local_patterns, ('operative-named', OPERATIVE_PATTERN)]
    stop = STOP.union(alias.lower() for alias in publisher_aliases)
    index=unique(catalogue,'DocumentUID');text=source['text']
    if (not isinstance(source.get('originalSHA256'),str)or not re.fullmatch('[a-f0-9]{64}',source['originalSHA256'])
            or not isinstance(source.get('sourceVersion'),str)or not source['sourceVersion'].strip()):
        raise ValueError('Original hash assertion and source version required')
    if source['documentUID'] not in index:raise ValueError('Source subject outside catalogue')
    if hashlib.sha256(text.encode()).hexdigest()!=source['textSHA256']:raise ValueError('Text hash differs')
    titles={uid:words(row.get('sourceTitle') or '', stop)for uid,row in index.items()}
    spans=[]
    # Prefer complete quoted names over an overlapping first-line prefix.
    for method,pattern in patterns:
        for match in pattern.finditer(text):
            start,end=match.span('title')
            if any(start<b and end>a for a,b,_ in spans):continue
            spans.append((start,end,method))
    rows=[]
    for start,end,method in sorted(spans):
        query=words(text[start:end], stop);candidates=[]
        if len(query)>=3:
            for uid,title in titles.items():
                if uid==source['documentUID']:continue
                shared=sorted(query&title);denominator=min(len(query),len(title))
                if denominator and len(shared)>=3 and len(shared)/denominator>=0.8:
                    candidates.append({'documentUID':uid,'sharedTokens':shared,'queryTokens':len(query),
                        'titleTokens':len(title),'overlapDenominator':denominator,
                        'overlapFraction':len(shared)/denominator})
        cue={'subjectDocumentUID':source['documentUID'],'sourceVersion':source['sourceVersion'],
            'originalSHA256':source['originalSHA256'],'textSHA256':source['textSHA256'],
            'start':start,'end':end,'literal':text[start:end],'method':method,
            'catalogueCompared':len(index),'candidateTargets':sorted(candidates,key=lambda x:x['documentUID']),
            'disposition':'unreviewed-title-cue','identityResolved':False,'editionResolved':False,
            'relationshipEstablished':False,'assessmentComplete':False,'nativeWrites':0,
            'retrievalRule':'all catalogue titles; >=3 shared non-stop tokens and >=0.8 overlap of smaller token set; terminal-s folding only'}
        cue['cueKey']=digest(cue);rows.append(cue)
    return rows


def inspection_warnings(text):
    """Advisory only: extraction success does not establish full visible text."""
    if not isinstance(text,str):raise ValueError('Inspection text required')
    pages=[p for p in text.split('\f')if p.strip()]
    stamps=re.findall(r'^\s*Docusign\s+Envelope\s+ID:[^\n]*',text,re.I|re.M)
    body=re.sub(r'^\s*Docusign\s+Envelope\s+ID:[^\n]*','',text,flags=re.I|re.M)
    if len(pages)>=3 and len(stamps)>=2 and len(body.strip())<1600:
        return ['signature-overlay-dominated-text: inspect original images/OCR; no full-text review claim from extraction success']
    return []
