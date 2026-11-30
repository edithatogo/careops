"""Validation repairs preserve query semantics and explicit total visibility.
SPDX-License-Identifier: Apache-2.0
"""
import copy
import unittest
from scripts.repair_report_validation import repair


class ReportRepairTests(unittest.TestCase):
    def test_published_schema_and_text_fit_preserve_content_and_font(self):
        files = {'definition/report.json': {'$schema': 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.4.0/schema.json'},
                 'definition/pages/a/visuals/b/visual.json': {'$schema': 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.14.0/schema.json',
                 'position': {'x': 0, 'y': 0, 'width': 1200, 'height': 48}, 'visual': {'visualType': 'textbox', 'objects': {'general': [{'properties': {'paragraphs': [{'textRuns': [{'value': 'Existing heading', 'textStyle': {'fontSize': '36pt'}}]}]}}]}}}}
        result, _ = repair(files)
        visual = result['definition/pages/a/visuals/b/visual.json']
        self.assertEqual(visual['visual']['objects'], files['definition/pages/a/visuals/b/visual.json']['visual']['objects'])
        self.assertGreaterEqual(visual['position']['height'], 57)
        self.assertTrue(result['definition/report.json']['$schema'].endswith('/3.3.0/schema.json'))
        self.assertTrue(visual['$schema'].endswith('/2.13.0/schema.json'))
        self.assertEqual(repair(result), (result, []))

    def test_metadata_repair_preserves_fields_filters_and_false_total(self):
        files = {'definition/report.json': {}, 'definition/pages/test/visuals/test/visual.json': {
            'filterConfig': {'filters': ['preserved']}, 'visual': {'visualType': 'tableEx',
            'query': {'queryState': {'Values': {'projections': [
                {'field': {'Column': {'Property': 'Title'}}, 'queryRef': 'Records.Title'},
                {'queryRef': 'Records.Key', 'nativeQueryRef': 'Existing key label'}]}}},
            'objects': {'total': [{'properties': {'show': {'expr': {'Literal': {'Value': 'false'}}}}}]}}}}
        before = copy.deepcopy(files)
        after, changes = repair(files)
        visual = after['definition/pages/test/visuals/test/visual.json']['visual']
        self.assertEqual(files, before)
        self.assertEqual(visual['query']['queryState']['Values']['projections'][0]['field'], {'Column': {'Property': 'Title'}})
        self.assertEqual(visual['query']['queryState']['Values']['projections'][1]['nativeQueryRef'], 'Existing key label')
        self.assertEqual(visual['objects']['total'][0]['properties']['totals']['expr']['Literal']['Value'], 'false')
        self.assertEqual(len(changes), 2)
        self.assertEqual(repair(after), (after, []))

    def test_theme_contents_preserved_and_conflicting_total_refused(self):
        files = {'definition/report.json': {'themeCollection': {'customTheme': {'name': 'registered.json', 'type': 'RegisteredResources'}},
                 'resourcePackages': [{'name': 'RegisteredResources', 'items': [{'name': 'registered.json', 'path': 'registered.json'}]}]},
                 'StaticResources/RegisteredResources/registered.json': {'name': 'old', 'dataColors': ['#123456']}}
        result, _ = repair(files)
        self.assertEqual(result['StaticResources/RegisteredResources/registered.json'], {'name': 'registered.json', 'dataColors': ['#123456']})
        files = {'definition/report.json': {}, 'definition/pages/a/visuals/b/visual.json': {
            'visual': {'visualType': 'tableEx', 'objects': {'total': [{'properties': {'show': False, 'totals': True}}]}}}}
        with self.assertRaises(ValueError):
            repair(files)
