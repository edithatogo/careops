"""Compare retained Word revisions without treating metadata drift as approval.

Offline, read-only comparison. Native pins, versioning, receipt persistence,
runtime admission and human decisions require their own evidence.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
from datetime import datetime
import xml.etree.ElementTree as ET
if __package__:
    from .ppg_workbook_xml import checked_xml_bytes
else:
    from ppg_workbook_xml import checked_xml_bytes
import zipfile

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
XSD = '{http://www.w3.org/2001/XMLSchema}'
MA = '{http://schemas.microsoft.com/office/2006/metadata/properties/metaAttributes}'
PROPERTIES = '{http://schemas.microsoft.com/office/2006/metadata/properties}properties'
STORE = '{http://schemas.openxmlformats.org/officeDocument/2006/customXml}'
MODIFIED = '{http://purl.org/dc/terms/}modified'


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _xml(raw):
    try:
        return checked_xml_bytes(raw)
    except ET.ParseError:
        raise ValueError('Malformed XML package part') from None


def _tree(node):
    text = node.text or ''
    if len(node) and not text.strip():
        text = ''
    tail = node.tail or ''
    return (node.tag, dict(node.attrib), text, tail if tail.strip() else '',
            [_tree(child) for child in node])


def _properties(before, after):
    a, b = _xml(before), _xml(after)
    _require(a.tag == b.tag == PROPERTIES, 'Unknown document metadata root')
    previous = {n.tag for n in a.iter()}
    previous_names = {n.tag.rsplit('}', 1)[-1] for n in a.iter()}
    added = set()
    for parent in b.iter():
        for child in list(parent):
            if child.tag in previous:
                continue
            name = child.tag.rsplit('}', 1)[-1]
            _require(name not in previous_names and re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', name),
                     'Added metadata identity collides with retained properties')
            _require(all(not (n.text or '').strip() and not (n.tail or '').strip()
                         and all(k == '{http://www.w3.org/2001/XMLSchema-instance}nil' and v == 'true'
                                 for k, v in n.attrib.items()) for n in child.iter()),
                     'New metadata property is not empty')
            added.add(name)
            parent.remove(child)
    _require(_tree(a) == _tree(b), 'Existing human metadata changed')
    return added


def _schema(before, after, added):
    a, b = _xml(before), _xml(after)
    expected = '{http://schemas.microsoft.com/office/2006/metadata/contentType}contentTypeSchema'
    _require(a.tag == b.tag == expected, 'Unknown content-type schema root')
    def normalize(node):
        for child in list(node):
            declared = child.attrib.get('name')
            referenced = child.attrib.get('ref', '').split(':')[-1]
            if child.tag == XSD + 'element' and (declared in added or referenced in added):
                node.remove(child)
            else:
                normalize(child)
        for name in ('versionID', 'fieldsID', 'contentTypeVersion'):
            node.attrib.pop(MA + name, None)
    normalize(a)
    normalize(b)
    _require(_tree(a) == _tree(b), 'Schema changes exceed empty added properties and version stamps')


def compare(before, after):
    """Return bounded preservation evidence; never return native readiness."""
    _require(isinstance(before, bytes) and isinstance(after, bytes)
             and 0 < len(before) <= 16_000_000 and 0 < len(after) <= 16_000_000,
             'Bounded Word byte inputs required')
    def package(raw):
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            names = archive.namelist()
            _require(len(names) == len(set(names)) and len(names) <= 500,
                     'Duplicate or excessive package entries')
            _require(all(not n.startswith('/') and '..' not in Path(n).parts and '\\' not in n for n in names),
                     'Unsafe package path')
            _require(sum(i.file_size for i in archive.infolist()) <= 32_000_000,
                     'Expanded package limit')
            return {n: archive.read(n) for n in names}
    a, b = package(before), package(after)
    _require('word/document.xml' in a and 'word/document.xml' in b, 'Word document part required')
    _require(not (a.keys() - b.keys()), 'Package part removed')
    added_parts = b.keys() - a.keys()
    _require(all(re.fullmatch(r'\[trash\]/[0-9]{4}\.dat', name) for name in added_parts),
             'New non-metadata package part')
    for name in b:
        if name.startswith('word/') and name.endswith('.xml'):
            _require(next(_xml(b[name]).iter(W + 'dataBinding'), None) is None,
                     'Custom XML binding requires separate document qualification')
    changed = sorted(name for name in a if a[name] != b[name])
    allowed = {'customXml/item1.xml', 'customXml/item3.xml', 'customXml/itemProps1.xml'}
    core = {n for n in changed if re.fullmatch(r'package/services/metadata/core-properties/[^/]+\.psmdcp', n)}
    _require(set(changed) <= allowed | core, 'Document, layout, control or other package content changed')
    properties = 'customXml/item3.xml'
    fields = _properties(a[properties], b[properties]) if properties in changed else set()
    schema = 'customXml/item1.xml'
    _require(not fields or schema in changed, 'New property lacks matching schema change')
    if schema in changed:
        _schema(a[schema], b[schema], fields)
    store = 'customXml/itemProps1.xml'
    if store in changed:
        x, y = _xml(a[store]), _xml(b[store])
        _require(x.tag == y.tag == STORE + 'datastoreItem', 'Unknown XML store root')
        x.attrib.pop(STORE + 'itemID', None)
        y.attrib.pop(STORE + 'itemID', None)
        _require(_tree(x) == _tree(y), 'XML store definition changed')
    for name in core:
        x, y = _xml(a[name]), _xml(b[name])
        for root in (x, y):
            for node in root.iter(MODIFIED):
                _require(node.text and datetime.fromisoformat(node.text.replace('Z', '+00:00')).tzinfo,
                         'Valid aware modified timestamp required')
                node.text = ''
        _require(_tree(x) == _tree(y), 'Core metadata changed beyond modified timestamp')
    count = sum(1 for node in _xml(b['word/document.xml']).iter(W + 'sdt')
                if node.find(W + 'sdtPr/' + W + 'tag') is not None)
    return {'schemaVersion': 1, 'metadataOnlyPreservation': True,
            'beforeSHA256': hashlib.sha256(before).hexdigest(),
            'afterSHA256': hashlib.sha256(after).hexdigest(),
            'wholeFileBytesEqual': before == after, 'changedParts': changed,
            'addedParts': sorted(added_parts), 'addedEmptyProperties': sorted(fields),
            'allOtherPartsByteExact': True, 'namedControlsPreserved': count,
            'nativeAdmissionQualified': False, 'realPolicyAuthority': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', type=Path, required=True)
    parser.add_argument('--after', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = compare(args.before.read_bytes(), args.after.read_bytes())
    with os.fdopen(os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w') as stream:
        json.dump(result, stream, indent=2)


if __name__ == '__main__':
    main()
