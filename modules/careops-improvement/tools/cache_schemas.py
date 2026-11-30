"""Fetch bounded, hash-pinned public validation schemas into a local cache."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

ROOT = Path(__file__).resolve().parents[1]
MAX_SCHEMA_BYTES = 5 * 1024 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        raise ValueError("Schema redirects require independent source qualification")


def read_manifest(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate schema manifest member")
            result[key] = value
        return result

    def invalid_constant(_value):
        raise ValueError("Non-finite schema manifest value")

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique,
                      parse_constant=invalid_constant)


def validate_entry(entry):
    if not isinstance(entry, dict) or set(entry) != {"path", "url", "sha256"}:
        raise ValueError("Exact schema source entry required")
    name = entry["path"]
    if not isinstance(name, str) or not name or "\\" in name:
        raise ValueError("Invalid schema cache path")
    path = PurePosixPath(name)
    if (path.is_absolute() or path.as_posix() != name or path.suffix not in {".json", ".xsd"}
            or any(not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", part)
                   or part in {".", ".."} for part in path.parts)):
        raise ValueError("Invalid schema cache path")
    url = entry["url"]
    if not isinstance(url, str) or url != url.strip():
        raise ValueError("Unqualified schema source URL")
    try:
        parsed = urlsplit(url)
        host, port = parsed.hostname, parsed.port
    except ValueError:
        raise ValueError("Unqualified schema source URL") from None
    common = (parsed.scheme == "https" and parsed.username is None and parsed.password is None
              and parsed.netloc == host and port is None and not parsed.query and not parsed.fragment
              and all(part not in {"", ".", ".."} for part in parsed.path.split("/")[1:]))
    fabric = (host == "developer.microsoft.com" and re.fullmatch(
        r"/json-schemas/fabric/item/[A-Za-z0-9_./-]+/schema\.json", parsed.path))
    rdl = (host == "raw.githubusercontent.com" and re.fullmatch(
        r"/microsoft/RdlMigration/[a-f0-9]{40}/RdlMigration\.UnitTest/reportdefinition\.xsd",
        parsed.path))
    if not common or not (fabric or rdl):
        raise ValueError("Unqualified schema source URL")
    if not isinstance(entry["sha256"], str) or not re.fullmatch(r"[a-f0-9]{64}", entry["sha256"]):
        raise ValueError("Exact SHA-256 schema pin required")
    return path


def checked_target(cache_root, relative):
    cache_root = Path(cache_root)
    if cache_root.is_symlink() or cache_root.parent.is_symlink():
        raise ValueError("Linked schema cache is not permitted")
    cache_root.mkdir(parents=True, exist_ok=True, mode=0o700)
    parent = cache_root
    for part in relative.parts[:-1]:
        parent = parent / part
        if parent.is_symlink():
            raise ValueError("Linked schema cache is not permitted")
        parent.mkdir(exist_ok=True, mode=0o700)
        if parent.is_symlink() or not parent.is_dir():
            raise ValueError("Invalid schema cache directory")
    target = parent / relative.name
    if target.is_symlink():
        raise ValueError("Linked schema cache is not permitted")
    return target


def cache_schemas(entries, cache_root, *, opener=None):
    if not isinstance(entries, list) or not entries:
        raise ValueError("Nonempty schema manifest required")
    paths = [validate_entry(entry) for entry in entries]
    if len(paths) != len(set(paths)):
        raise ValueError("Duplicate schema cache path")
    client = opener if opener is not None else build_opener(NoRedirect())
    for entry, relative in zip(entries, paths):
        target = checked_target(cache_root, relative)
        cached = target.exists()
        if cached:
            if not target.is_file() or target.stat().st_size > MAX_SCHEMA_BYTES:
                raise ValueError("Invalid or oversized cached schema")
            data = target.read_bytes()
        else:
            with client.open(entry["url"], timeout=30) as response:
                if response.geturl() != entry["url"]:
                    raise ValueError("Schema redirect refused")
                data = response.read(MAX_SCHEMA_BYTES + 1)
            if len(data) > MAX_SCHEMA_BYTES:
                raise ValueError("Schema exceeds size limit")
        if hashlib.sha256(data).hexdigest() != entry["sha256"]:
            raise ValueError("Schema digest changed; review the upstream revision")
        if not cached:
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
            with os.fdopen(os.open(target, flags, 0o600), "wb") as stream:
                stream.write(data)
            if target.is_symlink() or hashlib.sha256(target.read_bytes()).hexdigest() != entry["sha256"]:
                raise ValueError("Schema cache readback mismatch")


def main():
    entries = read_manifest(ROOT / "platform/analytics/schema-sources.json")
    cache_schemas(entries, ROOT / ".local/schema-cache")
    print("Hash-pinned schema cache verified")


if __name__ == "__main__":
    main()
