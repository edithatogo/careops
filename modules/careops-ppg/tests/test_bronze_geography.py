"""GeoParquet source fidelity and independent revision/recovery behavior.

SPDX-License-Identifier: Apache-2.0
"""
import copy
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import pyarrow.parquet as pq
import shapefile
from shapely import from_wkb

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import ppg_bronze_geography as geo

ROOT = Path(__file__).resolve().parents[1]
CW = [[0., 0.], [0., 4.], [4., 4.], [4., 0.], [0., 0.]]
HOLE = [[1., 1.], [2., 1.], [2., 2.], [1., 2.], [1., 1.]]


def contract(dataset='geography_lga_2025'):
    return json.loads((ROOT / ('config/bronze/' + dataset + '.json')).read_text())


def archive(c, codes=('00123', '00456'), shift=0, duplicate=False, deleted=False, z=False):
    shp = io.BytesIO(); shx = io.BytesIO(); dbf = io.BytesIO()
    with shapefile.Writer(shp=shp, shx=shx, dbf=dbf, shapeType=15 if z else 5) as writer:
        for f in c['layers'][0]['fields']:
            writer.field(f['name'], f['type'], f['length'], f['decimals'])
        for i, code in enumerate(codes):
            values = []
            for f in c['layers'][0]['fields']:
                if f['name'] in c['key_fields']:
                    values.append(codes[0] if duplicate else code)
                else:
                    values.append('name'[:f['length']] if f['type'] == 'C' else '1.2300')
            writer.record(*values)
            if i == 1 and not z:
                writer.null()
            elif z:
                writer.polyz([[[x + shift, y, 7.] for x, y in CW]])
            else:
                writer.poly([[[x + shift, y] for x, y in ring] for ring in [CW, HOLE]])
    db = bytearray(dbf.getvalue())
    if deleted:
        db[int.from_bytes(db[8:10], 'little')] = ord('*')
    output = io.BytesIO(); stem = c['layers'][0]['name'][:-4]
    with ZipFile(output, 'w') as archive:
        for ext, body in [('.shp', shp.getvalue()), ('.shx', shx.getvalue()), ('.dbf', bytes(db)),
                          ('.prj', c['layers'][0]['crs_wkt'].encode()), ('.cpg', b'UTF-8'),
                          ('.xml', b'<source>unchanged metadata</source>')]:
            archive.writestr(stem + ext, body)
    return output.getvalue()


class GeographyTests(unittest.TestCase):
    def test_full_fidelity_null_deleted_fixed_width_and_replay(self):
        c = contract(); body = archive(c, deleted=True)
        with tempfile.TemporaryDirectory() as root:
            result = geo.prepare(c, body, root); path = Path(result['manifest'])
            manifest = json.loads(path.read_text()); table = pq.read_table(path.parent / manifest['record_parts'][0]['name'])
            rows = table.to_pylist()
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]['LGA_CODE25'], '00123')
            self.assertTrue(rows[0]['SourceDeleted'])
            self.assertEqual(rows[0]['SourceDbfBytes'][0:1], b'*')
            self.assertIsNone(rows[1]['geometry'])
            self.assertEqual(geo.ring_fingerprints(geo.geometry_rings(from_wkb(rows[0]['geometry']))), geo.ring_fingerprints([CW, HOLE]))
            metadata = json.loads(table.schema.metadata[b'geo'])
            self.assertEqual(metadata['version'], '1.1.0')
            self.assertNotIn('orientation', metadata['columns']['geometry'])
            self.assertEqual(metadata['columns']['geometry']['crs']['name'], 'GDA2020')
            self.assertEqual(Path(result['original']).read_bytes(), body)
            for change in ['batch', 'crs']:
                changed = copy.deepcopy(manifest)
                if change == 'batch':
                    changed['batch_id'] = 'f' * 64
                else:
                    changed['geo']['columns']['geometry']['crs']['name'] = 'Changed CRS'
                path.write_text(json.dumps(changed))
                with self.assertRaisesRegex(ValueError, 'manifest drift'):
                    geo.verify_manifest(c, path)
            path.write_text(json.dumps(manifest))
            before = {p: p.stat().st_mtime_ns for p in path.parent.iterdir()}
            self.assertTrue(geo.prepare(c, body, root)['replayed'])
            self.assertEqual(before, {p: p.stat().st_mtime_ns for p in path.parent.iterdir()})
            part = path.parent / manifest['record_parts'][0]['name']; part.write_bytes(b'drift')
            with self.assertRaisesRegex(ValueError, 'artifact drift'):
                geo.prepare(c, body, root)

    def test_changed_revision_retains_previous_and_feature_identity(self):
        c = contract()
        with tempfile.TemporaryDirectory() as root:
            old = geo.prepare(c, archive(c), root); new = geo.prepare(c, archive(c, shift=1), root)
            self.assertNotEqual(old['batch_id'], new['batch_id'])
            def first(r):
                p = Path(r['manifest']); m = json.loads(p.read_text())
                return pq.read_table(p.parent / m['record_parts'][0]['name']).to_pylist()[0]
            self.assertEqual(first(old)['SourceKey'], first(new)['SourceKey'])
            self.assertNotEqual(first(old)['geometry'], first(new)['geometry'])
            self.assertTrue(Path(old['original']).exists())

    def test_duplicate_identity_and_unqualified_z_hold_with_original(self):
        c = contract()
        for body in [archive(c, duplicate=True), archive(c, z=True)]:
            with tempfile.TemporaryDirectory() as root:
                with self.assertRaises(ValueError):
                    geo.prepare(c, body, root)
                self.assertEqual(len(list(Path(root).glob('originals/*/*.zip'))), 1)
                self.assertEqual(list(Path(root).glob('batches/*')), [])

    def test_foreign_lock_held_and_failed_refresh_does_not_advance(self):
        c = contract(); body = archive(c)
        with tempfile.TemporaryDirectory() as root:
            lock = Path(root) / 'acquisition.lock'; lock.write_text('other-owner')
            with self.assertRaises(FileExistsError):
                geo.acquire(c, root)
            self.assertEqual(lock.read_text(), 'other-owner'); lock.unlink()
            http = {'sha256': geo.digest(body), 'etag': 'first', 'status': 200}
            with patch.object(geo, 'fetch', return_value=(body, http)):
                first = geo.acquire(c, root)
            state = Path(root) / 'state/acquisition.json'
            with patch.object(geo, 'fetch', return_value=(b'bad archive', {'status': 200})):
                with self.assertRaises(Exception):
                    geo.acquire(c, root)
            failed = json.loads(state.read_text())
            self.assertEqual(failed['capture'], first)
            self.assertIn('refresh_pending', failed)
            self.assertFalse(lock.exists())
            with patch.object(geo, 'fetch', return_value=(None, {'status': 304})):
                replay = geo.acquire(c, root)
            self.assertTrue(replay['prepared']['replayed'])
            self.assertNotIn('refresh_pending', json.loads(state.read_text()))

    def test_ckan_licence_or_selected_resource_change_holds(self):
        c = contract('geography_mmm2023'); url = c['download_url']
        metadata = {'success': True, 'result': {'id': url.split('/dataset/')[1].split('/')[0],
            'license_title': c['licence']['title'], 'license_url': c['licence']['url'], 'license_id': 'cc-by-2.5',
            'resources': [{'id': url.split('/resource/')[1].split('/')[0], 'url': url, 'format': 'ZIP'}]}}
        geo.validate_metadata(c, json.dumps(metadata))
        for field, value in [('license_id', 'changed'), ('resources', [])]:
            changed = copy.deepcopy(metadata); changed['result'][field] = value
            with self.assertRaises(ValueError):
                geo.validate_metadata(c, json.dumps(changed))

    def test_ambiguous_hole_and_unclosed_ring_are_never_repaired(self):
        source = shapefile.Shape(5, points=list(reversed(CW)), parts=[0])
        with self.assertRaisesRegex(ValueError, 'Ambiguous'):
            geo.convert_geometry(source)
        source = shapefile.Shape(5, points=CW[:-1], parts=[0])
        with self.assertRaisesRegex(ValueError, 'Unclosed'):
            geo.convert_geometry(source)

    def test_dws_repeated_sa3_features_and_shp_metadata_label(self):
        c = contract('geography_dws_specialist'); body = archive(c)
        with tempfile.TemporaryDirectory() as root:
            result = geo.prepare(c, body, root); path = Path(result['manifest'])
            manifest = json.loads(path.read_text())
            rows = pq.read_table(path.parent / manifest['record_parts'][0]['name']).to_pylist()
            self.assertEqual(rows[0]['SA3'], rows[1]['SA3'])
            self.assertNotEqual(rows[0]['SourceKey'], rows[1]['SourceKey'])
        url = c['download_url']
        metadata = {'success': True, 'result': {'id': url.split('/dataset/')[1].split('/')[0],
            'license_title': c['licence']['title'], 'license_url': c['licence']['url'], 'license_id': 'cc-by-2.5',
            'resources': [{'id': url.split('/resource/')[1].split('/')[0], 'url': url, 'format': 'SHP'}]}}
        geo.validate_metadata(c, json.dumps(metadata))
        metadata['result']['resources'][0]['format'] = 'ZIP'
        with self.assertRaises(ValueError):
            geo.validate_metadata(c, json.dumps(metadata))


if __name__ == '__main__':
    unittest.main()
