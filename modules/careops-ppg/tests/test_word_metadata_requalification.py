import io
import unittest
import zipfile

from scripts.ppg_word_metadata_requalification import compare


W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
MA = 'http://schemas.microsoft.com/office/2006/metadata/properties/metaAttributes'


def fixture(*, extended=False, title='Retained human title', new_value='', bound=False):
    added_schema = '<x:element name="RequirementRegisterLink" type="x:string"/>' if extended else ''
    added_property = '<f:RequirementRegisterLink>' + new_value + '</f:RequirementRegisterLink>' if extended else ''
    parts = {
        'word/document.xml': f'<w:document xmlns:w="{W}"><w:sdt><w:sdtPr><w:tag w:val="fixture"/></w:sdtPr><w:sdtContent><w:t>Human edit</w:t></w:sdtContent></w:sdt></w:document>'.encode(),
        'word/header1.xml': (f'<w:hdr xmlns:w="{W}">' + ('<w:dataBinding/>' if bound else '') + '</w:hdr>').encode(),
        'customXml/item1.xml': (f'<c:contentTypeSchema xmlns:c="http://schemas.microsoft.com/office/2006/metadata/contentType" xmlns:x="http://www.w3.org/2001/XMLSchema" xmlns:m="{MA}" m:versionID="{2 if extended else 1}"><x:schema m:fieldsID="{2 if extended else 1}"><x:element name="Title" type="x:string"/>{added_schema}</x:schema></c:contentTypeSchema>').encode(),
        'customXml/item3.xml': ('<p:properties xmlns:p="http://schemas.microsoft.com/office/2006/metadata/properties" xmlns:f="urn:fictional:fields"><p:documentManagement><f:Title>' + title + '</f:Title>' + added_property + '</p:documentManagement></p:properties>').encode(),
        'customXml/itemProps1.xml': ('<d:datastoreItem xmlns:d="http://schemas.openxmlformats.org/officeDocument/2006/customXml" d:itemID="' + ('fixture-new' if extended else 'fixture-old') + '"/>').encode(),
        'package/services/metadata/core-properties/fixture.psmdcp': ('<c:coreProperties xmlns:c="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:d="http://purl.org/dc/terms/"><d:modified>2026-10-' + ('27' if extended else '25') + 'T00:00:00Z</d:modified></c:coreProperties>').encode(),
        '[Content_Types].xml': b'<Types/>',
    }
    if extended:
        parts['[trash]/0008.dat'] = b'retained server package metadata'
    return parts


def package(parts):
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w') as archive:
        for name, value in parts.items():
            archive.writestr(name, value)
    return out.getvalue()


class WordMetadataRequalification(unittest.TestCase):
    def test_empty_property_schema_stamps_store_identity_and_modified_time(self):
        before, after = package(fixture()), package(fixture(extended=True))
        result = compare(before, after)
        self.assertTrue(result['metadataOnlyPreservation'])
        self.assertEqual(result['addedEmptyProperties'], ['RequirementRegisterLink'])
        self.assertEqual(result['namedControlsPreserved'], 1)
        self.assertFalse(result['wholeFileBytesEqual'])
        self.assertFalse(result['nativeAdmissionQualified'])
        self.assertFalse(result['realPolicyAuthority'])
        self.assertTrue(compare(before, before)['wholeFileBytesEqual'])

    def test_text_layout_and_new_nonmetadata_parts_are_refused(self):
        for name, content in [('word/document.xml', b'changed'), ('word/styles.xml', b'<styles/>')]:
            after = fixture(extended=True)
            after[name] = content
            with self.subTest(name=name), self.assertRaises(ValueError):
                compare(package(fixture()), package(after))

    def test_human_metadata_values_including_spaces_and_nonempty_additions_refuse(self):
        for values in [dict(title='Changed title'), dict(title=' Retained human title '), dict(new_value='proposed decision')]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                compare(package(fixture()), package(fixture(extended=True, **values)))

    def test_binding_in_any_word_part_and_unrelated_schema_changes_refuse(self):
        with self.assertRaises(ValueError):
            compare(package(fixture(bound=True)), package(fixture(extended=True, bound=True)))
        after = fixture(extended=True)
        after['customXml/item1.xml'] = after['customXml/item1.xml'].replace(b'type="x:string"', b'type="x:integer"', 1)
        with self.assertRaises(ValueError):
            compare(package(fixture()), package(after))

    def test_removed_package_part_refused(self):
        after = fixture(extended=True)
        del after['word/header1.xml']
        with self.assertRaises(ValueError):
            compare(package(fixture()), package(after))
