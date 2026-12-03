"""Apache-2.0. Bounded original-byte packages for catalogue recovery.

No network, credentials or native writes. Reject incomplete or modified packages
before a caller can restore anything. Original business/native identities remain
provenance; a restore does not recreate historical platform IDs or versions.
"""
from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import zipfile

MAX_MEMBER = 128 * 1024 * 1024
MAX_TOTAL = 512 * 1024 * 1024
MAX_MEMBERS = 4096


def _name(name):
    if (not isinstance(name, str) or not name or '\\' in name
            or any(ord(c) < 32 or ord(c) == 127 for c in name) or ':' in name
            or PurePosixPath(name).is_absolute()
            or any(p in ('', '.', '..') for p in name.split('/'))):
        raise ValueError('Safe package member name required')
    return name


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def build_package(members, context):
    if not members or len(members) >= MAX_MEMBERS or 'manifest.json' in members:
        raise ValueError('Bounded nonempty original member set required')
    total = 0
    inventory = []
    for name, raw in sorted(members.items()):
        _name(name)
        if not isinstance(raw, bytes) or len(raw) > MAX_MEMBER:
            raise ValueError('Bounded original bytes required')
        total += len(raw)
        inventory.append(dict(name=name, bytes=len(raw), sha256=_sha(raw)))
    for name in members:
        if any('/'.join(name.split('/')[:i]) in members for i in range(1, len(name.split('/')))):
            raise ValueError('File/directory membership conflict')
    if total > MAX_TOTAL:
        raise ValueError('Package total exceeds bound')
    manifest = dict(schemaVersion=1, context=context, members=inventory)
    encoded = json.dumps(manifest, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()
    if len(encoded) > MAX_MEMBER or total + len(encoded) > MAX_TOTAL:
        raise ValueError('Manifest and package total exceed bound')
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w', compression=zipfile.ZIP_DEFLATED) as package:
        for name, raw in sorted({**members, 'manifest.json': encoded}.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 10, 28, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (stat.S_IFREG | 0o600) << 16
            package.writestr(info, raw)
    return stream.getvalue()


def verify_package(raw, expected_sha256):
    if not isinstance(raw, bytes) or _sha(raw) != expected_sha256:
        raise ValueError('Downloaded package hash differs')
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as package:
            infos = package.infolist()
            names = [x.filename for x in infos]
            if len(names) != len(set(names)) or not 1 < len(names) <= MAX_MEMBERS:
                raise ValueError('Unique bounded package membership required')
            for name in names:
                if any('/'.join(name.split('/')[:i]) in names for i in range(1, len(name.split('/')))):
                    raise ValueError('File/directory membership conflict')
            for item in infos:
                _name(item.filename)
                mode = item.external_attr >> 16
                if (item.is_dir() or stat.S_IFMT(mode) not in (0, stat.S_IFREG) or item.flag_bits & 1
                        or item.file_size > MAX_MEMBER):
                    raise ValueError('Regular unencrypted bounded members required')
            if sum(x.file_size for x in infos) > MAX_TOTAL or 'manifest.json' not in names:
                raise ValueError('Bounded package and manifest required')
            manifest = json.loads(package.read('manifest.json'))
            if manifest.get('schemaVersion') != 1 or not isinstance(manifest.get('members'), list):
                raise ValueError('Known recovery manifest required')
            expected = manifest['members']
            selected = [x['name'] for x in expected]
            if len(selected) != len(set(selected)) or set(selected) != set(names)-{'manifest.json'}:
                raise ValueError('Complete exact package membership required')
            verified = {}
            for entry in expected:
                name = _name(entry['name'])
                if type(entry.get('bytes')) is not int or not 0 <= entry['bytes'] <= MAX_MEMBER:
                    raise ValueError('Exact member byte count required')
                data = package.read(name)
                if len(data) != entry['bytes'] or _sha(data) != entry['sha256']:
                    raise ValueError('Original member hash/size differs')
                verified[name] = data
            return manifest, verified
    except (zipfile.BadZipFile, KeyError, TypeError, json.JSONDecodeError) as error:
        raise ValueError('Invalid complete recovery package') from error


def reconstruct_package(raw, expected_sha256, destination):
    manifest, members = verify_package(raw, expected_sha256)
    target = Path(destination)
    # Require a fresh target; never overwrite prior evidence or follow symlinks.
    target.mkdir(mode=0o700, parents=False, exist_ok=False)
    for name, data in members.items():
        path = target / name
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with path.open('xb') as file:
            file.write(data)
        path.chmod(0o600)
    return manifest


def rebind_capture_record(record, file_bindings, recovery_list_url):
    """Rebind a new Capture/evidence Collection through explicit verified artifacts.

    Preserve old source and edition assertions. An evidence Collection need not
    have a source `data.file`; use its verified native artifact binding instead.
    Existing native rows are not edited by this offline preparation helper.
    """
    import copy
    from urllib.parse import urlsplit, urlencode, unquote

    list_url = urlsplit(recovery_list_url)
    if (list_url.scheme != 'https' or not (list_url.hostname or '').endswith('.sharepoint.com')
            or list_url.username or list_url.password or list_url.query or list_url.fragment
            or '/Lists/' not in list_url.path):
        raise ValueError('Explicit isolated recovery List URL required')
    if record.get('kind') not in ('Capture', 'Collection'):
        raise ValueError('Capture or evidence Collection required')
    result = copy.deepcopy(record)
    data = result['data']
    origin = data.get('nativeURL')
    matches = [b for b in file_bindings if unquote(b['sourceURL']) == unquote(origin or '')]
    if len(matches) != 1:
        raise ValueError('Unique verified native artifact binding required')
    binding = matches[0]
    target = urlsplit(binding['restoredURL'])
    if (target.scheme != 'https' or target.netloc != list_url.netloc
            or target.username or target.password or target.query or target.fragment
            or not target.path.startswith(list_url.path.split('/Lists/')[0]+'/')):
        raise ValueError('Artifact outside isolated recovery site')
    if target.path.rsplit('/', 1)[-1] != 'ECR-'+binding['sourceName'] or unquote(target.path) == unquote(urlsplit(origin).path):
        raise ValueError('Distinct ECR artifact namespace required')
    expected_hash = data.get('sha256') or data.get('verificationManifestSHA256')
    expected_bytes = data.get('bytes') if 'bytes' in data else data.get('verificationManifestBytes')
    if expected_hash != binding['sha256'] or expected_bytes != binding['bytes']:
        raise ValueError('Artifact bytes differ from source metadata')
    _name(binding['sourceName'])
    if data.get('file', binding['sourceName']) != binding['sourceName']:
        raise ValueError('Capture original filename differs')
    if data.get('originNativeURL', origin) != origin:
        raise ValueError('Preserve conflicting original provenance')
    data['originNativeURL'] = origin
    data['nativeURL'] = binding['restoredURL']
    data['file'] = binding['sourceName']
    if record.get('publicationKey'):
        data['relatedRecordsURL'] = recovery_list_url+'?'+urlencode({'FilterField1':'PublicationKey','FilterValue1':record['publicationKey']})
    return result


def artifact_inventory(records):
    """Account for every native artifact referenced by the source record graph.

    Collection evidence is included even without a Capture kind or `data.file`.
    This inventory does not select publications or replace the frozen cohort.
    """
    from urllib.parse import urlsplit, unquote

    files = {}
    for record in records:
        data = record['data']
        source = data.get('nativeURL')
        if not source:
            continue
        parsed = urlsplit(source)
        if (parsed.scheme != 'https' or not (parsed.hostname or '').endswith('.sharepoint.com')
                or parsed.username or parsed.password or parsed.query or parsed.fragment):
            raise ValueError('Stable source native artifact URL required')
        name = _name(unquote(parsed.path).rsplit('/', 1)[-1])
        if '/' in name or data.get('file', name) != name:
            raise ValueError('Source artifact filename differs from native location')
        sha = data.get('sha256') or data.get('verificationManifestSHA256')
        size = data.get('bytes') if 'bytes' in data else data.get('verificationManifestBytes')
        if (not isinstance(sha, str) or len(sha) != 64
                or any(c not in '0123456789abcdef' for c in sha)
                or type(size) is not int or not 0 < size <= MAX_MEMBER):
            raise ValueError('Exact native artifact hash and size required')
        row = dict(name=name, sha256=sha, bytes=size, nativeURL=source,
                   role='source-original' if record['kind'] == 'Capture' else 'source-evidence',
                   recordKeys=[record['key']])
        if name in files:
            previous = files[name]
            if any(previous[k] != row[k] for k in ['sha256', 'bytes']) or unquote(previous['nativeURL']) != unquote(source):
                raise ValueError('Conflicting source artifact assertions')
            previous['recordKeys'].append(record['key'])
        else:
            files[name] = row
    return list(files.values())


def verify_business_graph(source_records, recovered_records):
    """Compare all business assertions, allowing only explicit recovery bindings."""
    import copy
    from urllib.parse import urlsplit, unquote

    source = {r['key']: r for r in source_records}
    recovered = {r['key']: r for r in recovered_records}
    if (len(source) != len(source_records) or len(recovered) != len(recovered_records)
            or set(source) != set(recovered)):
        raise ValueError('Exact unique business-key coverage required')
    local = {'nativeURL', 'originNativeURL', 'relatedRecordsURL',
             'recoveryAssociationManifestURL', 'recoveryAssociationManifestSHA256',
             'recoveryAssociationManifestBytes', 'recoveryPackageURL',
             'recoveryPackageSHA256', 'recoveryPackageBytes', 'recoverySourceMetadataSnapshot'}
    for key, original in source.items():
        left, right = copy.deepcopy(original), copy.deepcopy(recovered[key])
        if (original['kind'] == 'Collection' and 'file' not in original['data']
                and original['data'].get('nativeURL') and 'file' in right['data']):
            name = unquote(urlsplit(original['data']['nativeURL']).path).rsplit('/', 1)[-1]
            if right['data'].pop('file') != name:
                raise ValueError('Evidence Collection filename differs')
        for name in local:
            left['data'].pop(name, None)
            right['data'].pop(name, None)
        if left != right:
            raise ValueError('Business/source/edition assertion changed during recovery')
    return {'businessRecordsVerified': len(source), 'applicabilityDecisionsMadeByRecovery': False}
