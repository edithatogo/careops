"""Select exact ROR identities without recrawling an accepted full release."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
from scripts.ror_source import from_release, reference_candidates


class RORSourceTests(unittest.TestCase):
    def test_same_label_multiple_organisations_stays_ambiguous_without_assignment(self):
        records = [{'id': 'https://ror.org/012345678', 'names': [{'value': 'Example Hospital'}]},
                   {'id': 'https://ror.org/012345679', 'names': [{'value': 'Example Hospital'}]}]
        reference = {'version': 'fictional-1', 'units': [
            {'OrganisationKey': 'LOCAL:1', 'OrganisationName': 'Example Hospital', 'Aliases': []},
            {'OrganisationKey': 'LOCAL:2', 'OrganisationName': 'Unmatched Hospital', 'Aliases': []}]}
        result = reference_candidates(records, reference)
        self.assertEqual(len(result[0]['matches']), 2)
        self.assertFalse(result[0]['identity_assignment'])
        self.assertEqual(result[1]['state'], 'unmatched')

    def test_release_selection_preserves_unknown_fields_inactive_status_and_all_relationships(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'release.zip'
            identity = 'https://ror.org/012345678'
            records = [dict(id=identity, status='inactive', names=[dict(value='Example Hospital', types=['ror_display'])],
                            locations=[], relationships=[dict(type='Successor', id='https://ror.org/012345679')], unknown={'retain':None}),
                       dict(id='https://ror.org/012345679', names=[], locations=[])]
            with ZipFile(path, 'w') as z:
                z.writestr('release.json', json.dumps(records))
            metadata = dict(id=1, doi='10.5281/zenodo.1', conceptrecid='6347574',
                metadata=dict(description='Release contains ROR IDs and metadata for 2 research organizations'),
                files=[dict(size=path.stat().st_size, checksum='md5:' + hashlib.md5(path.read_bytes()).hexdigest())])
            out = from_release(path, metadata, [identity])
            self.assertEqual(out['raw_records'][identity], records[0])
            self.assertEqual(out['organisations'][0]['Status'], 'inactive')
            self.assertEqual(out['organisations'][0]['Relationships'], records[0]['relationships'])
            self.assertEqual(out['provider_requests'], 0)
            with self.assertRaisesRegex(ValueError, 'absent'):
                from_release(path, metadata, ['https://ror.org/000000001'])
            metadata['files'][0]['checksum'] = 'md5:' + '0' * 32
            with self.assertRaisesRegex(ValueError, 'checksum'):
                from_release(path, metadata, [identity])
