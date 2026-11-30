# Invoke with the explicitly selected repository-local Python3.15.1.
"""
Open Access Full-Text Paper Downloader and Archiver for CHHHS Publications.

Automated, keyless retrieval of open-access full-text PDFs using:
  1. Europe PMC / PubMed Central (PMC) direct PDF rendering
  2. Direct Open Access URLs (OpenAlex OAUrl)
  3. Repository landing page discovery (citation_pdf_url metadata tags)

Saves retrieved PDFs locally into data/papers/{CanonicalKey}.pdf and updates
registry metadata with download status, timestamps, and file sizes.
Public HTTPS addresses are checked and pinned at each redirect; proxies and
non-public addresses are not used. Filename-sensitive key characters are
percent-encoded, and existing links or files changed during download are refused.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import http.client
import ipaddress
import json
import math
import os
import re
import socket
import stat
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote, urljoin, urlsplit

USER_AGENT = (
    "CHHHS-Research-Publications/1.0 "
    "(mailto:{{POLITE_EMAIL}}; Cairns and Hinterland Hospital and Health Service)"
)

DEFAULT_PAPERS_DIR = Path("data/papers")
DEFAULT_SEED_PATH = Path("private/ops/sharepoint-seed/publication-registry-seed.json")
DEFAULT_SEED_CSV = Path("private/ops/sharepoint-seed/publication-registry-seed.csv")


def sanitize_filename(name: str) -> str:
    """Sanitize string for use as a filesystem filename."""
    return re.sub(r'[^a-zA-Z0-9_\-]', '_', name)


def extract_pdf_url_from_html(html_text: str, base_url: str) -> Optional[str]:
    """Search HTML text for standard scholarly meta tags pointing to full-text PDF."""
    patterns = [
        r'<meta\s+name=["\']citation_pdf_url["\']\s+content=["\']([^"\']+)["\']',
        r'<meta\s+content=["\']([^"\']+)["\']\s+name=["\']citation_pdf_url["\']',
        r'<meta\s+name=["\']eprints\.document_url["\']\s+content=["\']([^"\']+\.pdf)["\']',
        r'<a\s+[^>]*href=["\']([^"\']+\.pdf(?:\?[^"\']*)?)["\'][^>]*>(?:Download|PDF|Full\s*Text)',
    ]
    for pattern in patterns:
        match = re.search(pattern, html_text, re.IGNORECASE)
        if match:
            url = match.group(1).strip()
            if url.startswith("//"):
                return "https:" + url
            elif url.startswith("/"):
                # Relative URL, resolve with base
                m = re.match(r'(https?://[^/]+)', base_url)
                if m:
                    return m.group(1) + url
            elif url.startswith("http://") or url.startswith("https://"):
                return url
    return None


class _PinnedHTTPSConnection(http.client.HTTPSConnection):
    """Connect to a checked address while verifying TLS for the original host."""

    def __init__(self, host: str, address: str, timeout: int):
        super().__init__(host, port=443, timeout=timeout)
        self._checked_address = address

    def connect(self):
        raw = socket.create_connection((self._checked_address, 443), self.timeout)
        try:
            self.sock = self._context.wrap_socket(raw, server_hostname=self.host)
        except BaseException:
            raw.close()
            raise


def _checked_https_target(url: str):
    if not isinstance(url, str) or any(ord(c) < 33 or ord(c) == 127 or c == "\\" for c in url):
        raise ValueError("Invalid public HTTPS URL")
    try:
        parsed = urlsplit(url)
        port = parsed.port
    except ValueError:
        raise ValueError("Invalid public HTTPS URL") from None
    if (parsed.scheme.lower() != "https" or not parsed.hostname or parsed.username is not None
            or parsed.password is not None or port not in (None, 443) or parsed.fragment):
        raise ValueError("A public HTTPS URL without credentials or a custom port is required")
    host = parsed.hostname
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        raise ValueError("An HTTPS hostname is required")
    try:
        host = host.encode("idna").decode("ascii").lower()
    except UnicodeError:
        raise ValueError("Invalid HTTPS hostname") from None
    if (len(host) > 253 or not all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                                    for label in host.rstrip(".").split("."))):
        raise ValueError("Invalid HTTPS hostname")
    addresses = []
    for family, _, _, _, address in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM):
        if family not in (socket.AF_INET, socket.AF_INET6):
            continue
        ip = ipaddress.ip_address(address[0])
        if not ip.is_global or (ip.version == 6 and ip.ipv4_mapped is not None and not ip.ipv4_mapped.is_global):
            raise ValueError("HTTPS host resolved to a non-public address")
        addresses.append(str(ip))
    if not addresses:
        raise ValueError("HTTPS host has no public address")
    target = parsed.path or "/"
    if parsed.query:
        target += "?" + parsed.query
    return host, addresses[0], target


def fetch_url(url: str, timeout: int = 20, max_bytes: int = 50 * 1024 * 1024) -> Tuple[int, bytes, str]:
    """Fetch bounded HTTPS content, rechecking and pinning every redirect."""
    if (type(max_bytes) is not int or max_bytes < 1 or isinstance(timeout, bool)
            or not isinstance(timeout, (int, float)) or not math.isfinite(timeout) or timeout <= 0):
        raise ValueError("Positive timeout and byte limit required")
    for redirects in range(6):
        host, address, target = _checked_https_target(url)
        connection = _PinnedHTTPSConnection(host, address, timeout)
        try:
            connection.request("GET", target, headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/pdf,application/xhtml+xml,text/html,*/*",
            })
            response = connection.getresponse()
            if response.status in (301, 302, 303, 307, 308):
                location = response.getheader("Location")
                if not location or redirects == 5:
                    raise ValueError("Missing or excessive HTTPS redirect")
                url = urljoin(url, location)
                continue
            body = response.read(max_bytes + 1)
            if len(body) > max_bytes:
                raise ValueError("Response exceeds byte limit")
            return response.status, body, (response.getheader("Content-Type") or "").lower()
        finally:
            connection.close()
    raise ValueError("Excessive HTTPS redirects")


def _paper_filename(key: str) -> str:
    if not isinstance(key, str) or not key or any(ord(c) < 32 or ord(c) == 127 for c in key):
        raise ValueError("A nonempty publication key without control characters is required")
    name = quote(key, safe="-_.:")
    if len(name) > 200:
        name = "!h" + hashlib.sha256(key.encode("utf-8")).hexdigest()
    return name + ".pdf"


def _file_state(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _open_paper(path: Path, flags: int):
    if not hasattr(os, "O_NOFOLLOW"):
        raise RuntimeError("Safe PDF file opening is unavailable on this platform")
    fd = os.open(path, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("PDF target must be a regular, unlinked file")
        return fd, info
    except BaseException:
        os.close(fd)
        raise


def _save_paper(path: Path, data: bytes, previous):
    flags = os.O_WRONLY | (os.O_CREAT | os.O_EXCL if previous is None else 0)
    fd, info = _open_paper(path, flags)
    with os.fdopen(fd, "wb") as stream:
        if previous is not None and _file_state(info) != previous:
            raise ValueError("PDF target changed during download")
        os.ftruncate(stream.fileno(), 0)
        stream.write(data)


def get_candidate_urls(item: Dict[str, Any]) -> List[Tuple[str, str]]:
    """
    Generate ordered list of (url, source_label) candidates for a publication.
    """
    candidates: List[Tuple[str, str]] = []
    seen = set()

    pmcid = (item.get("PMCID") or "").strip()
    if pmcid:
        if not pmcid.upper().startswith("PMC"):
            pmcid = f"PMC{pmcid}"
        # Europe PMC direct PDF renderer (fast, reliable)
        epmc_url = f"https://europepmc.org/articles/{pmcid}?pdf=render"
        candidates.append((epmc_url, "EuropePMC"))
        seen.add(epmc_url)
        # NCBI PMC direct fallback
        ncbi_url = f"https://www.ncbi.nlm.nih.gov/pmc/articles/{pmcid}/pdf/"
        candidates.append((ncbi_url, "PubMedCentral"))
        seen.add(ncbi_url)

    epmc_ft = (item.get("EuropePMC_FullTextURL") or "").strip()
    if epmc_ft and epmc_ft not in seen:
        candidates.append((epmc_ft, "EuropePMC_FullText"))
        seen.add(epmc_ft)

    oa_url = (item.get("OAUrl") or "").strip()
    if oa_url and oa_url not in seen:
        candidates.append((oa_url, "OpenAlex_OAUrl"))
        seen.add(oa_url)

    return candidates


def download_single_paper(
    item: Dict[str, Any],
    output_dir: Path,
    force: bool = False,
    delay: float = 0.2,
) -> Dict[str, Any]:
    """
    Attempt downloading full-text PDF for a single publication.
    Returns download result metadata.
    """
    canonical_key = item.get("CanonicalKey") or sanitize_filename(item.get("Title", "unknown")[:50])
    target_filename = _paper_filename(canonical_key)
    target_path = output_dir / target_filename

    # If file already exists and is valid, reuse
    previous = None
    try:
        descriptor, info = _open_paper(target_path, os.O_RDONLY)
    except FileNotFoundError:
        pass
    else:
        with os.fdopen(descriptor, "rb") as existing:
            previous = _file_state(info)
            if not force and info.st_size > 1024 and existing.read(5).startswith(b"%PDF-"):
                return {
                    "CanonicalKey": canonical_key,
                    "PDFDownloadStatus": "Already Exists",
                    "LocalPDFPath": str(target_path),
                    "PDFDownloadedUTC": datetime.fromtimestamp(info.st_mtime, tz=timezone.utc).isoformat(),
                    "PDFFileSize": info.st_size,
                    "PDFSourceURL": item.get("PDFSourceURL", ""),
                }

    candidates = get_candidate_urls(item)
    if not candidates:
        return {
            "CanonicalKey": canonical_key,
            "PDFDownloadStatus": "No Open Access URL Available",
            "LocalPDFPath": "",
            "PDFDownloadedUTC": "",
            "PDFFileSize": 0,
            "PDFSourceURL": "",
        }

    for url, label in candidates:
        try:
            time.sleep(delay)
            status, body, content_type = fetch_url(url)
        except Exception:
            continue
        if status != 200 or len(body) < 20:
            continue

        # Check if direct PDF; file safety errors must remain visible.
        if body.startswith(b"%PDF-") and len(body) >= 1024:
            _save_paper(target_path, body, previous)
            now_utc = datetime.now(timezone.utc).isoformat()
            return {
                "CanonicalKey": canonical_key,
                "PDFDownloadStatus": "Downloaded",
                "LocalPDFPath": str(target_path),
                "PDFDownloadedUTC": now_utc,
                "PDFFileSize": len(body),
                "PDFSourceURL": url,
                "PDFSource": label,
            }

        # If HTML, attempt to find citation_pdf_url.
        if "text/html" in content_type or "application/xhtml" in content_type:
            try:
                html_str = body[:500000].decode("utf-8", errors="ignore")
                discovered_pdf_url = extract_pdf_url_from_html(html_str, url)
                if not discovered_pdf_url or discovered_pdf_url == url:
                    continue
                time.sleep(delay)
                d_status, d_body, _ = fetch_url(discovered_pdf_url)
            except Exception:
                continue
            if d_status == 200 and d_body.startswith(b"%PDF-") and len(d_body) >= 1024:
                _save_paper(target_path, d_body, previous)
                now_utc = datetime.now(timezone.utc).isoformat()
                return {
                    "CanonicalKey": canonical_key,
                    "PDFDownloadStatus": "Downloaded",
                    "LocalPDFPath": str(target_path),
                    "PDFDownloadedUTC": now_utc,
                    "PDFFileSize": len(d_body),
                    "PDFSourceURL": discovered_pdf_url,
                    "PDFSource": f"{label}_DiscoveredPDF",
                }

    return {
        "CanonicalKey": canonical_key,
        "PDFDownloadStatus": "Download Failed: Unreachable, Unsafe, or Paywalled",
        "LocalPDFPath": "",
        "PDFDownloadedUTC": "",
        "PDFFileSize": 0,
        "PDFSourceURL": "",
    }


def download_papers(
    publications: List[Dict[str, Any]],
    output_dir: Path = DEFAULT_PAPERS_DIR,
    month: Optional[str] = None,
    limit: Optional[int] = None,
    canonical_key: Optional[str] = None,
    force: bool = False,
    delay: float = 0.2,
    seed_json_path: Optional[Path] = None,
    seed_csv_path: Optional[Path] = None,
) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """
    Batch download papers matching criteria.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    # Filter target list
    targets = publications
    if canonical_key:
        targets = [p for p in targets if p.get("CanonicalKey") == canonical_key]
    elif month:
        targets = [p for p in targets if p.get("PublicationMonth") == month]

    # Prioritize items with OA links, sorting PMCID items first
    targets = [p for p in targets if p.get("PMCID") or p.get("EuropePMC_FullTextURL") or p.get("OAUrl")]
    targets.sort(key=lambda x: (0 if (x.get("PMCID") or "").strip() else 1, 0 if (x.get("EuropePMC_FullTextURL") or "").strip() else 1))

    if limit and limit > 0:
        targets = targets[:limit]

    stats = {"total_targeted": len(targets), "downloaded": 0, "already_exists": 0, "failed": 0}
    results: List[Dict[str, Any]] = []

    print(f"Beginning download run for {len(targets)} publications into '{output_dir}'...")

    for i, item in enumerate(targets, 1):
        res = download_single_paper(item, output_dir, force=force, delay=delay)
        results.append(res)
        status = res["PDFDownloadStatus"]
        if status == "Downloaded":
            stats["downloaded"] += 1
            print(f"[{i}/{len(targets)}] [OK] Downloaded: {res['CanonicalKey'][:16]}... ({res['PDFFileSize'] // 1024} KB) from {res.get('PDFSource', 'Direct')}")
        elif status == "Already Exists":
            stats["already_exists"] += 1
            print(f"[{i}/{len(targets)}] [SKIP] Already on disk: {res['CanonicalKey'][:16]}...")
        else:
            stats["failed"] += 1
            print(f"[{i}/{len(targets)}] [FAIL] {res['CanonicalKey'][:16]}... ({status})")

        # Periodically flush progress to seed every 25 items
        if seed_json_path and seed_csv_path and (i % 25 == 0):
            try:
                update_seed_registry(seed_json_path, seed_csv_path, results)
            except Exception:
                pass

    return results, stats



def update_seed_registry(
    seed_json_path: Path,
    seed_csv_path: Path,
    download_results: List[Dict[str, Any]],
) -> int:
    """Update seed JSON and CSV files with download results."""
    if not seed_json_path.exists():
        return 0

    with open(seed_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    res_map = {r["CanonicalKey"]: r for r in download_results if r.get("CanonicalKey")}
    updated_count = 0

    for item in data:
        key = item.get("CanonicalKey")
        if key in res_map:
            res = res_map[key]
            # Only update if downloaded or already exists, or not yet set
            if res["PDFDownloadStatus"] in ("Downloaded", "Already Exists"):
                item["LocalPDFPath"] = res["LocalPDFPath"]
                item["PDFDownloadStatus"] = res["PDFDownloadStatus"]
                item["PDFDownloadedUTC"] = res["PDFDownloadedUTC"]
                item["PDFFileSize"] = res["PDFFileSize"]
                if res.get("PDFSourceURL"):
                    item["PDFSourceURL"] = res["PDFSourceURL"]
                updated_count += 1
            elif not item.get("PDFDownloadStatus"):
                item["PDFDownloadStatus"] = res["PDFDownloadStatus"]

    # Write back JSON
    with open(seed_json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    # Write back CSV
    if seed_csv_path.exists() and data:
        all_fieldnames: List[str] = []
        for r in data:
            for k in r.keys():
                if k not in all_fieldnames:
                    all_fieldnames.append(k)

        with open(seed_csv_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=all_fieldnames)
            writer.writeheader()
            for r in data:
                writer.writerow(r)

    return updated_count


def main():
    parser = argparse.ArgumentParser(description="Download and archive Open Access full-text research papers.")
    parser.add_argument("--month", type=str, help="Target publication month (YYYY-MM), e.g. 2026-08")
    parser.add_argument("--limit", type=int, help="Maximum number of papers to download")
    parser.add_argument("--canonical-key", type=str, help="Specific CanonicalKey to download")
    parser.add_argument("--all", action="store_true", help="Download all available OA papers")
    parser.add_argument("--force", action="store_true", help="Force re-download even if file already exists")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_PAPERS_DIR, help="Destination directory for PDFs")
    parser.add_argument("--seed-json", type=Path, default=DEFAULT_SEED_PATH, help="Path to seed registry JSON")
    parser.add_argument("--seed-csv", type=Path, default=DEFAULT_SEED_CSV, help="Path to seed registry CSV")
    parser.add_argument("--no-update-seed", action="store_true", help="Do not update the seed files")
    args = parser.parse_args()

    if not args.seed_json.exists():
        print(f"Error: Seed registry JSON not found at {args.seed_json}", file=sys.stderr)
        sys.exit(1)

    with open(args.seed_json, "r", encoding="utf-8") as f:
        data = json.load(f)

    results, stats = download_papers(
        publications=data,
        output_dir=args.output_dir,
        month=args.month,
        limit=args.limit,
        canonical_key=args.canonical_key,
        force=args.force,
        seed_json_path=None if args.no_update_seed else args.seed_json,
        seed_csv_path=None if args.no_update_seed else args.seed_csv,
    )

    print("\nDownload Summary:")
    print(f"  Targeted:       {stats['total_targeted']}")
    print(f"  Downloaded:     {stats['downloaded']}")
    print(f"  Already Exists: {stats['already_exists']}")
    print(f"  Failed/Closed:  {stats['failed']}")

    if not args.no_update_seed and results:
        updated = update_seed_registry(args.seed_json, args.seed_csv, results)
        print(f"Updated {updated} seed registry records with PDF download metadata.")


if __name__ == "__main__":
    main()
