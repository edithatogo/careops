import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
from scripts.verify_ror_release_archive import verify


class ReleaseVerificationTests(unittest.TestCase):
    def test_full_json_including_inactive_country_records_and_original_bytes_required(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'release.zip'
            with ZipFile(path, 'w') as z:
                z.writestr('release.json', json.dumps([
                    {'id': 'https://ror.org/012345678', 'status': 'inactive',
                     'locations': [{'geonames_details': {'country_code': 'AU'}}]},
                    {'id': 'https://ror.org/012345679', 'status': 'active', 'locations': []}]))
            metadata = {'id': 1, 'doi': '10.5281/zenodo.1', 'conceptrecid': '6347574',
                        'metadata': {'description': 'Release contains ROR IDs and metadata for 2 research organizations'},
                        'files': [{'size': path.stat().st_size,
                                   'checksum': 'md5:' + hashlib.md5(path.read_bytes()).hexdigest()}]}
            result = verify(path, metadata)
            self.assertEqual(result['all_records'], 2)
            self.assertEqual(result['australian_records'], 1)
            metadata['metadata']['description'] = 'Release contains ROR IDs and metadata for 3 research organizations'
            with self.assertRaises(ValueError): verify(path, metadata)
            metadata['files'][0]['checksum'] = 'md5:' + '0' * 32
            with self.assertRaises(ValueError): verify(path, metadata)
