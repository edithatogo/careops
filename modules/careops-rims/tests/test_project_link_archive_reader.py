import base64
import unittest
from scripts.prepare_project_link_archive_reader import prepare
from scripts.deploy_report_definition import fingerprint,parts


class ProjectLinkArchiveReaderTests(unittest.TestCase):
    def test_exact_scoped_expression_and_unchanged_other_parts(self):
        expression='expression ProjectLinkProjection =\n\tlet\n\t\tValidated = if Record.HasFields(Parsed, Required) then Payload else error "Incomplete project-link projection"\n\tin Validated\n\nexpression RelevanceProjection = "protected"\n'
        model={'definition':{'format':'TMDL','parts':[{'path':'definition/expressions.tmdl','payloadType':'InlineBase64','payload':base64.b64encode(expression.encode()).decode()},{'path':'definition/model.tmdl','payloadType':'InlineBase64','payload':base64.b64encode(b'protected').decode()}]}}
        target={'site':'https://example.sharepoint.com/personal/example_operator','parent':'/Documents/Fictional archive','child':'project-links-'+'a'*24}
        profile={'archiveSite':target['site'],'archiveFolder':target['parent']}
        marker={'source_records':442,'legacy_records':1,'reviewed_bridges':0,'files':[{'name':'journal.json','bytes':1,'sha256':'a'*64},{'name':'projection.json','bytes':1,'sha256':'b'*64}],'source_keys':['fixture']}
        result=prepare(model,expected_sha256=fingerprint(model),target=target,marker=marker,profile=profile)
        changed=parts(result['candidate']);text=changed['definition/expressions.tmdl'].decode()
        self.assertIn('expression RelevanceProjection = "protected"',text)
        self.assertIn('"candidate"',text);self.assertIn('List.Count(ArchiveSource)=442',text)
        self.assertIn('List.IsEmpty(_)',text);self.assertEqual(changed['definition/model.tmdl'],b'protected')
        with self.assertRaises(ValueError):prepare(result['candidate'],expected_sha256=fingerprint(result['candidate']),target=target,marker=marker,profile=profile)
        with self.assertRaises(ValueError):prepare(model,expected_sha256=fingerprint(model),target=target,marker=marker,profile={**profile,'archiveFolder':'/Documents/Other'})
