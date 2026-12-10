"""Fictional connector tests run the workflow JSON read from the candidate ZIP."""

import copy
import json
import os
import sqlite3
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile

from intake import campaign, casework, flows, recruitment
from intake.solution import BASE, VERSION, save
from tests.flow_fixture import LocalTarget, expression, fixtures, packaged_flows


def snapshot_scenario(name, target, runs):
    """Save the fixture after its assertions pass. A standalone test leaves no file."""
    if not (dest := os.environ.get("JMO_REHEARSAL_EVIDENCE")):
        return
    folder = Path(dest)
    with target.db() as src, closing(sqlite3.connect(folder / (name + ".sqlite"))) as snapshot:
        src.backup(snapshot)
    save(folder / (name + ".json"), [r["results"] for r in runs])


class IntakeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package = Path(
            os.environ.get(
                "JMO_TEST_ZIP",
                f".private/alm/v{VERSION}/JMORecruitmentBootstrap_{VERSION.replace('.', '_')}.zip",
            )
        )
        if not cls.package.is_file():
            raise unittest.SkipTest(f"private ALM package not present: {cls.package}")
        with ZipFile(cls.package) as package:
            cls.flows = packaged_flows(package)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.target = LocalTarget(Path(self.temp.name) / "lists.sqlite", fixtures()["A"])
        self.replay(self.target, "A")

    def replay(self, target, profile):
        self.t = target
        self.profile = fixtures()[profile]
        self.t.configure(self.profile)
        self.response = {"resourceData": {"responseId": 17}}
        self.answers = {
            "contact": "worker@example.invalid",
            "service": "river",
            "term": "term-1",
            "supervision": "requested",
        }
        self.t.set_response(17, self.answers)

    def form(self):
        return self.t.run(self.flows[8], self.response)

    def campaign(self, batch=None, **changes):
        batch = copy.deepcopy(self.profile["batch"] if batch is None else batch)
        batch.update(changes)
        return self.t.run(self.flows[10], self.t.publish(batch))

    def test_double_forms_same_item_and_one_supervisor_task(self):
        first = self.form()
        second = self.form()
        self.assertEqual(first["status"], "Succeeded", first)
        self.assertEqual(second["status"], "Succeeded", second)
        self.assertEqual(first["results"], second["results"])
        self.assertEqual(len(self.t.rows("Applications")), 1)
        self.assertEqual(first["results"][0]["applicationId"], self.t.rows("Applications")[0]["ID"])
        self.assertEqual(len(self.t.rows("SupervisorTasks")), 1)
        task = self.t.rows("SupervisorTasks")[0]
        self.assertNotIn("worker@example.invalid", json.dumps(task))
        self.assertIn("term-1", json.dumps(task))
        self.assertIn("correction", first["results"][0]["workerNextStep"].lower())

        snapshot_scenario("forms-replay", self.t, [first, second])

    def test_racing_forms_and_lost_create_reply(self):
        self.t.barrier = threading.Barrier(2)
        with ThreadPoolExecutor(max_workers=2) as pool:
            runs = list(pool.map(lambda _: self.form(), range(2)))
        self.assertTrue(all(r["status"] == "Succeeded" for r in runs), runs)
        self.assertEqual(runs[0]["results"], runs[1]["results"])
        self.assertEqual(len(self.t.rows("Applications")), 1)
        snapshot_scenario("concurrent", self.t, runs)
        self.t.barrier = None
        self.response["resourceData"]["responseId"] = 18
        self.t.set_response(18, self.answers)
        self.t.lose_ack = "Applications"
        recovered = self.form()
        self.assertEqual(recovered["status"], "Succeeded", recovered)
        self.assertEqual(self.form()["results"], recovered["results"])
        self.assertEqual(len(self.t.rows("Applications")), 2)

    def test_changed_response_preserves_original_and_staff_edits(self):
        first = self.form()
        self.t.staff_edit("Applications", self.t.rows("Applications")[0]["IntakeKey"], "manager comment")
        self.t.set_response(17, self.answers | {"contact": "corrected@example.invalid"})
        attempts = [first]
        for _ in range(2):
            result = self.form()
            attempts.append(result)
            self.assertEqual(result["status"], "Succeeded", result)
            self.assertEqual(result["results"][0]["applicationId"], first["results"][0]["applicationId"])
            self.assertEqual(result["results"][0]["disposition"], "Review")
        self.assertEqual(len(self.t.rows("Applications")), 1)
        self.assertIn("worker@example.invalid", self.t.rows("Applications")[0]["SourceSnapshot"])
        self.assertEqual(self.t.rows("Applications")[0]["StaffNote"], "manager comment")
        self.assertEqual(len(self.t.rows("Reviews")), 1)

        snapshot_scenario("changed-answers", self.t, attempts)

    def test_json_order_preserves_the_same_answers(self):
        first = self.form()
        app = self.t.rows("Applications")[0]
        original = json.loads(app["SourceSnapshot"])
        with self.t.db() as db:
            db.execute(
                "UPDATE items SET data=json_set(data,'$.SourceSnapshot',?) WHERE list='Applications'",
                (json.dumps(original, sort_keys=True, indent=2),),
            )
        self.assertEqual(self.form()["results"], first["results"])
        self.assertEqual(self.t.rows("Reviews"), [])

    def test_second_form_same_numeric_id_and_distinct_submission(self):
        first = self.form()["results"][0]
        self.response["resourceData"]["responseId"] = 18
        self.t.set_response(18, self.answers)
        another = self.form()["results"][0]
        self.replay(self.target, "B")
        second = self.form()
        self.assertEqual(second["status"], "Succeeded", second)
        rows = self.t.rows("Applications")
        self.assertEqual(len(rows), 3)
        self.assertEqual(len({r["IntakeKey"] for r in rows}), 3)
        self.assertEqual(
            {first["applicationId"], another["applicationId"], second["results"][0]["applicationId"]},
            {r["ID"] for r in rows},
        )

    def test_missing_or_wrong_binding_stops_before_create(self):
        for field, value in [
            ("EnforceUniqueValues", False),
            ("Indexed", False),
            ("Required", False),
            ("TypeAsString", "Note"),
        ]:
            with self.subTest(field=field):
                self.t.columns["Applications"][field] = value
                result = self.form()
                self.assertEqual(result["status"], "Failed", result)
                self.assertEqual(self.t.rows("Applications"), [])
                self.t.configure(self.profile)
        self.t.set_response(17, {"contact": "only@example.invalid"})
        self.assertEqual(self.form()["status"], "Failed")
        self.assertEqual(self.t.rows("Applications"), [])

    def test_delayed_readback_does_not_repeat_the_write(self):
        self.t.delayed_reads["Applications"] = 2
        run = self.form()
        self.assertEqual(run["status"], "Succeeded", run)
        self.assertEqual(len(self.t.rows("Applications")), 1)
        self.assertEqual(self.t.delayed_reads["Applications"], 0)
        self.assertEqual(run["results"][0]["applicationId"], self.t.rows("Applications")[0]["ID"])

    def test_uncertain_write_checks_storage_and_stays_recoverable(self):
        self.t.hide_reads = "Applications"
        run = self.form()
        self.assertEqual(run["status"], "Failed", run)
        self.assertEqual(len(self.t.rows("Applications")), 1)
        self.t.hide_reads = None
        self.assertEqual(self.form()["status"], "Succeeded")
        self.assertEqual(len(self.t.rows("Applications")), 1)

    def test_campaign_replay_one_application_two_preferences(self):
        event = self.t.publish(self.profile["batch"])
        first = self.t.run(self.flows[10], event)
        second = self.t.run(self.flows[10], event)
        copied = self.campaign()
        for result in (first, second, copied):
            self.assertEqual(result["status"], "Succeeded", result)
            self.assertEqual(result["results"], first["results"])
        self.assertEqual(sum(r["IntakeKey"].startswith("batch/") for r in self.t.rows("Batches")), 1)
        self.assertEqual(len(self.t.rows("Applications")), 1)
        self.assertEqual(len(self.t.rows("Preferences")), 2)
        self.assertEqual(len(self.t.rows("SupervisorTasks")), 1)
        app = self.t.rows("Applications")[0]
        self.assertEqual({p["ApplicationId"] for p in self.t.rows("Preferences")}, {app["ID"]})
        self.assertEqual({p["Service"] for p in self.t.rows("SupervisorTasks")}, {"river"})

        snapshot_scenario("campaign-handoff", self.t, [first, second, copied])

    def test_changed_batch_or_unauthorised_scope_cannot_add_apps(self):
        self.assertEqual(self.campaign()["status"], "Succeeded")
        changed = copy.deepcopy(self.profile["batch"])
        changed["applications"][0]["id"] = "another-worker"
        self.assertEqual(self.campaign(changed)["status"], "Failed")
        self.assertEqual(self.campaign(facility="other-site", batchId="wrong-site")["status"], "Failed")
        self.assertEqual(self.campaign(expectedCount=8, batchId="bad-count")["status"], "Failed")
        self.t.publisher = "someone-else@example.invalid"
        self.assertEqual(self.campaign(batchId="unauthorised")["status"], "Failed")
        self.assertEqual(sum(r["IntakeKey"].startswith("batch/") for r in self.t.rows("Batches")), 1)
        self.assertEqual(len(self.t.rows("Applications")), 1)

    def test_partial_campaign_resumes_and_unagreed_revisions_are_held(self):
        self.t.reject_once = "Preferences"
        self.assertEqual(self.campaign()["status"], "Failed")
        self.assertEqual(self.campaign()["status"], "Succeeded")
        self.assertEqual(len(self.t.rows("Preferences")), 2)
        for patch in ({"revision": 2}, {"withdrawn": True}, {"linkedFormsKey": "unconfirmed"}):
            changed = copy.deepcopy(self.profile["batch"])
            changed["applications"][0].update(patch)
            self.assertEqual(self.campaign(changed, batchId="review")["status"], "Failed")
        self.assertEqual(len(self.t.rows("Applications")), 1)

    def test_source_registration_and_trigger_binding(self):
        self.t.params["FormId (jmow_FormId)"] = "a-different-subscription"
        self.assertEqual(self.form()["status"], "Failed")
        self.t.configure(self.profile)
        wrong = dict(self.profile, formId="reused-namespace")
        self.t.configure(wrong, register=False)
        self.t.set_response(17, self.answers)
        self.assertEqual(self.form()["status"], "Failed")
        self.assertEqual(self.t.rows("Applications"), [])
        self.t.configure(self.profile)
        first = self.form()
        self.assertEqual(first["results"][0]["caseReference"], "JMO-RIV-17")
        self.assertEqual(self.t.rows("SupervisorTasks")[0]["CaseReference"], "JMO-RIV-17")
        self.response["resourceData"]["responseId"] = "17"
        self.assertEqual(self.form()["results"], first["results"])

    def test_forms_id_and_token_formats_are_checked_before_create(self):
        for response_id in ("017", "17.0", " 17", "2147483648", 0):
            with self.subTest(response_id=response_id):
                self.response["resourceData"]["responseId"] = response_id
                self.assertEqual(self.form()["status"], "Failed")
        self.response["resourceData"]["responseId"] = "17"
        self.t.set_response(17, self.answers | {"term": "term/1"})
        self.assertEqual(self.form()["status"], "Failed")
        self.assertEqual(self.t.rows("Applications"), [])

    def test_malformed_campaign_identifiers_prevent_any_batch_write(self):
        for field in ("batchId", "workerRef", "approval", "preference"):
            with self.subTest(field=field):
                batch = copy.deepcopy(self.profile["batch"])
                batch["contract"] = "jmo-campaign/2"
                application = batch["applications"][0]
                application["state"] = "active"
                if field == "batchId":
                    batch[field] = "bad id"
                elif field == "workerRef":
                    application[field] = "BAD-REF"
                elif field == "approval":
                    application["match"] = {"responseId": 17, "approval": "not/allowed"}
                else:
                    application["preferences"][0]["id"] = "p'1"
                self.assertEqual(self.campaign(batch)["status"], "Failed")
                self.assertEqual(self.t.rows("Batches"), [])
                self.assertEqual(self.t.rows("Applications"), [])

    def test_two_applications_and_duplicate_preference(self):
        batch = copy.deepcopy(self.profile["batch"])
        other = copy.deepcopy(batch["applications"][0])
        other.update(id="app-105", workerRef="fictional-worker-105")
        batch["applications"].append(other)
        batch["expectedCount"] = 2
        result = self.campaign(batch)
        self.assertEqual(result["status"], "Succeeded", result)
        self.assertEqual(len(self.t.rows("Applications")), 2)
        self.assertEqual(len(self.t.rows("Preferences")), 4)
        self.assertEqual(self.campaign(batch)["results"], result["results"])
        batch["applications"][0]["preferences"][1]["id"] = "p1"
        self.assertEqual(self.campaign(batch, batchId="duplicate-pref")["status"], "Failed")
        self.assertEqual(sum(r["IntakeKey"].startswith("batch/") for r in self.t.rows("Batches")), 1)

    def test_archived_case_replay_cannot_open_a_supervision_task(self):
        self.t.reject_once = "SupervisorTasks"
        self.assertEqual(self.form()["status"], "Failed")
        with self.t.db() as db:
            db.execute(
                "UPDATE items SET data=json_set(data,'$.RecordState','Archived') WHERE list='Applications'"
            )
        result = self.form()
        self.assertEqual(result["status"], "Succeeded", result)
        self.assertEqual(result["results"][0]["disposition"], "Closed")
        self.assertEqual(self.t.rows("SupervisorTasks"), [])
        self.assertEqual(len(self.t.rows("Applications")), 1)

    def test_campaign_archive_stops_partial_handoff(self):
        self.t.reject_once = "Preferences"
        self.assertEqual(self.campaign()["status"], "Failed")
        with self.t.db() as db:
            db.execute(
                "UPDATE items SET data=json_set(data,'$.RecordState','Archived') WHERE list='Applications'"
            )
        before = self.t.rows("Preferences")
        self.assertEqual(self.campaign()["status"], "Succeeded")
        self.assertEqual(self.t.rows("Preferences"), before)
        self.assertFalse(self.t.rows("SupervisorTasks"))

    def test_unreadable_schema_and_wrong_internal_type(self):
        self.t.denied_metadata = "Applications"
        self.assertEqual(self.form()["status"], "Failed")
        self.assertFalse(self.t.rows("Applications"))
        self.t.denied_metadata = None
        self.t.field_types["Applications"]["RecordState"]["TypeAsString"] = "Integer"
        self.assertEqual(self.form()["status"], "Failed")
        self.assertFalse(self.t.rows("Applications"))
        self.t.configure(self.profile)
        self.t.field_types["SourceBindings"]["SourceFormId"]["EnforceUniqueValues"] = False
        self.assertEqual(self.form()["status"], "Failed")
        self.assertFalse(self.t.rows("Applications"))

    def test_review_write_failure_replays_into_original_case(self):
        first = self.form()["results"][0]
        self.t.set_response(17, self.answers | {"term": "term-2"})
        self.t.reject_once = "Reviews"
        self.assertEqual(self.form()["status"], "Failed")
        self.assertFalse(self.t.rows("Reviews"))
        self.assertEqual(self.form()["results"][0]["applicationId"], first["applicationId"])
        self.assertEqual(len(self.t.rows("Reviews")), 1)
        self.assertEqual(len(self.t.rows("Applications")), 1)

    def test_supervision_is_opt_in_and_service_scoped(self):
        for rid, service, choice in [(18, "hill", "requested"), (19, "river", "not-requested")]:
            self.response["resourceData"]["responseId"] = rid
            self.t.set_response(rid, self.answers | {"service": service, "supervision": choice})
            self.assertEqual(self.form()["status"], "Succeeded")
        self.assertEqual(self.t.rows("SupervisorTasks"), [])
        self.assertEqual(len(self.t.rows("Applications")), 2)

    def test_independent_second_deployment(self):
        target = dict(self.profile, site="https://second.example.invalid/sites/fictional")
        second = LocalTarget(Path(self.temp.name) / "second.sqlite", target)
        second.set_response(17, self.answers)
        self.assertEqual(second.run(self.flows[8], self.response)["status"], "Succeeded")
        self.assertEqual(len(second.rows("Applications")), 1)
        self.assertEqual(self.t.rows("Applications"), [])

    def revision_file(self, revision, *, state="active", match=None, batch_id=None):
        batch = copy.deepcopy(self.profile["batch"])
        batch.update(contract="jmo-campaign/2", batchId=batch_id or f"revision-{revision}")
        record = batch["applications"][0]
        record.update(revision=revision, state=state)
        if match is not None:
            record["match"] = match
        if state == "withdrawn":
            record["preferences"] = []
        elif revision > 1:
            record["preferences"] = [record["preferences"][0] | {"term": f"term-{revision}"}]
        return batch

    def approve_pair(self, response_id=17, application="app-104", approval="steward-approval-1"):
        match = {"responseId": response_id, "approval": approval}
        campaign_key = f"campaign/{self.profile['issuer']}/{self.profile['campaign']}/{application}"
        forms_key = f"forms/{self.profile['namespace']}/{response_id}"
        info = {
            "canonicalKey": forms_key,
            "workerRef": "fictional-worker-104",
            "approval": approval,
            "facility": self.profile["facility"],
            "round": self.profile["round"],
        }
        row = {
            "Title": campaign_key,
            "IntakeKey": campaign_key,
            "CanonicalKey": forms_key,
            "SourceSnapshot": json.dumps(info),
        }
        with self.t.db() as db:
            db.execute(
                "INSERT INTO items(list,key,data) VALUES(?,?,?)",
                ("ConfirmedMatches", campaign_key, json.dumps(row)),
            )
        return match

    def assert_campaign_current(self, revision, state, terms):
        [row] = self.t.rows("CampaignRecords")
        self.assertEqual((row["CurrentRevision"], row["CampaignState"]), (revision, state))
        self.assertEqual([p["term"] for p in json.loads(row["CurrentPreferences"])], terms)
        return row

    def test_campaign_correction_withdrawal_and_older_replay(self):
        original = self.campaign()
        self.assertEqual(original["status"], "Succeeded", original)
        app_id = original["results"][0]["applicationId"]
        self.assert_campaign_current(1, "active", ["term-1", "term-2"])
        self.t.staff_edit(
            "Applications", self.t.rows("Applications")[0]["IntakeKey"], "keep interview note"
        )
        correction = self.revision_file(2)
        changed = self.campaign(correction)
        replay = self.campaign(correction)
        self.assertEqual(changed["status"], "Succeeded", changed)
        self.assertEqual(changed["results"], replay["results"])
        self.assertEqual(self.assert_campaign_current(2, "active", ["term-2"])["ApplicationId"], app_id)
        snapshot_scenario("campaign-correction", self.t, [original, changed, replay])
        old = self.campaign()
        self.assertEqual(old["results"][0]["disposition"], "Stale", old)
        withdrawal = self.revision_file(3, state="withdrawn")
        withdrawn = self.campaign(withdrawal)
        self.assertEqual(withdrawn["status"], "Succeeded", withdrawn)
        self.assertEqual(withdrawn["results"], self.campaign(withdrawal)["results"])
        self.assertEqual(self.campaign(correction)["results"][0]["disposition"], "Stale")
        self.assertEqual(self.campaign(self.revision_file(4))["status"], "Failed")
        self.assert_campaign_current(3, "withdrawn", [])
        [app] = self.t.rows("Applications")
        self.assertEqual(app["ID"], app_id)
        self.assertEqual(app["StaffNote"], "keep interview note")
        snapshot_scenario("campaign-revisions", self.t, [original, changed, withdrawn, old])

    def test_confirmed_link_forms_first_keeps_one_case(self):
        forms = self.form()
        match = self.approve_pair()
        campaign = self.campaign(self.revision_file(1, match=match))
        self.assertEqual(campaign["status"], "Succeeded", campaign)
        self.assertEqual(campaign["results"][0]["applicationId"], forms["results"][0]["applicationId"])
        withdrawal = self.campaign(self.revision_file(2, state="withdrawn", match=match))
        self.assertEqual(withdrawal["status"], "Succeeded", withdrawal)
        duplicate = self.form()
        self.assertEqual(duplicate["results"], forms["results"])
        self.assertEqual(duplicate["results"][0]["disposition"], "Received")
        [app] = self.t.rows("Applications")
        [source] = self.t.rows("CampaignRecords")
        self.assertEqual(source["CanonicalKey"], app["IntakeKey"])
        self.assertEqual(app["RecordState"], "Open")
        self.assertEqual(app["CaseReference"], "JMO-RIV-17")
        snapshot_scenario("confirmed-match", self.t, [forms, campaign, withdrawal, duplicate])

    def test_confirmed_link_campaign_first_keeps_forms_answers_and_case(self):
        match = self.approve_pair()
        campaign = self.campaign(self.revision_file(1, match=match))
        self.assertEqual(campaign["status"], "Succeeded", campaign)
        [first] = self.t.rows("Applications")
        self.t.staff_edit("Applications", first["IntakeKey"], "keep local note")
        self.t.lose_merge_reply = "Applications"
        result = self.form()
        self.assertEqual(result["status"], "Succeeded", result)
        self.assertEqual(result["results"][0]["applicationId"], first["ID"])
        [app] = self.t.rows("Applications")
        self.assertEqual(json.loads(app["SourceSnapshot"])["answers"], self.answers)
        self.assertEqual(app["StaffNote"], "keep local note")
        self.assertEqual(self.form()["results"], result["results"])
        self.assertEqual(self.t.rows("Reviews"), [])
        snapshot_scenario("campaign-first-match", self.t, [campaign, result])

    def test_confirmed_link_concurrent_with_both_creates_in_flight(self):
        match = self.approve_pair()
        event = self.t.publish(self.revision_file(1, match=match))
        self.t.barrier = threading.Barrier(2)
        with ThreadPoolExecutor(max_workers=2) as pool:
            form = pool.submit(self.form)
            campaign = pool.submit(self.t.run, self.flows[10], event)
            outputs = [form.result(), campaign.result()]
        self.assertTrue(all(r["status"] == "Succeeded" for r in outputs), outputs)
        [app] = self.t.rows("Applications")
        self.assertEqual({r["results"][0]["applicationId"] for r in outputs}, {app["ID"]})
        self.assertEqual(len(self.t.rows("CampaignRecords")), 1)
        snapshot_scenario("concurrent-match", self.t, outputs)

    def test_confirmed_link_replays_after_interrupted_application_create(self):
        match = self.approve_pair()
        batch = self.revision_file(1, match=match)
        self.t.reject_once = "Applications"
        self.assertEqual(self.campaign(batch)["status"], "Failed")
        self.assertEqual(self.t.rows("Applications"), [])
        self.assertEqual(len(self.t.rows("CampaignRecords")), 1)
        first = self.form()
        repeated = self.campaign(batch)
        self.assertEqual(repeated["status"], "Succeeded", repeated)
        self.assertEqual(repeated["results"][0]["applicationId"], first["results"][0]["applicationId"])
        self.assertEqual(len(self.t.rows("Applications")), 1)

    def test_unconfirmed_or_late_match_is_held_for_the_steward(self):
        form = self.form()
        claim = {"responseId": 17, "approval": "made-up-approval"}
        for _ in range(2):
            self.assertEqual(self.campaign(self.revision_file(1, match=claim))["status"], "Failed")
        self.assertEqual(len(self.t.rows("Applications")), 1)
        self.assertEqual(len(self.t.rows("Reviews")), 1)
        valid = self.approve_pair()
        batch = self.revision_file(1, match=valid, batch_id="valid-match")
        self.assertEqual(
            self.campaign(batch)["results"][0]["applicationId"], form["results"][0]["applicationId"]
        )
        self.assertEqual(len(self.t.rows("Applications")), 1)
        self.replay(self.t, "B")
        self.assertEqual(self.campaign(batch)["status"], "Failed")
        self.assertEqual(len(self.t.rows("Applications")), 1)

    def test_conflicting_revision_and_failed_projection_preserve_current(self):
        self.assertEqual(self.campaign()["status"], "Succeeded")
        batch = self.revision_file(2)
        self.t.reject_once = "Preferences"
        self.assertEqual(self.campaign(batch)["status"], "Failed")
        self.assert_campaign_current(1, "active", ["term-1", "term-2"])
        changed = copy.deepcopy(batch)
        changed["batchId"] = "conflicting-revision"
        changed["applications"][0]["preferences"][0]["term"] = "contradictory"
        self.assertEqual(self.campaign(changed)["status"], "Failed")
        self.assert_campaign_current(1, "active", ["term-1", "term-2"])
        self.t.lose_merge_reply = "CampaignRecords"
        self.assertEqual(self.campaign(batch)["status"], "Succeeded")
        self.assert_campaign_current(2, "active", ["term-2"])

    def test_link_after_a_standalone_campaign_case_is_held(self):
        self.assertEqual(self.campaign()["status"], "Succeeded")
        match = self.approve_pair()
        request = self.revision_file(2, match=match)
        self.assertEqual(self.campaign(request)["status"], "Failed")
        [app] = self.t.rows("Applications")
        self.assertTrue(app["IntakeKey"].startswith("campaign/"))
        self.assertEqual(len(self.t.rows("Reviews")), 1)
        self.assert_campaign_current(1, "active", ["term-1", "term-2"])

    def test_withdrawal_of_unknown_case_cannot_create_an_application(self):
        result = self.campaign(self.revision_file(2, state="withdrawn"))
        self.assertEqual(result["status"], "Failed", result)
        self.assertEqual(self.t.rows("Applications"), [])
        self.assertEqual(self.t.rows("CampaignRecords"), [])

    def test_competing_correction_and_withdrawal_fence_stale_etag(self):
        self.assertEqual(self.campaign()["status"], "Succeeded")
        correction = self.t.publish(self.revision_file(2))
        withdrawal = self.t.publish(self.revision_file(3, state="withdrawn"))
        self.t.merge_barrier = threading.Barrier(2)
        with ThreadPoolExecutor(max_workers=2) as pool:
            runs = list(pool.map(lambda event: self.t.run(self.flows[10], event), [correction, withdrawal]))
        self.t.merge_barrier = None
        self.assertTrue(any(["Merge_campaign", "ConnectorError"] in run["errors"] for run in runs), runs)
        recovered = self.t.run(self.flows[10], withdrawal)
        self.assertEqual(recovered["status"], "Succeeded", recovered)
        self.assert_campaign_current(3, "withdrawn", [])
        self.assertEqual(len(self.t.rows("Applications")), 1)
        self.assertEqual(self.t.run(self.flows[10], correction)["results"][0]["disposition"], "Stale")

    def test_legacy_campaign_rows_reuse_application_and_preference_ids(self):
        # Seed the previously packaged source-key and preference shapes, with no revision projection.
        key = "campaign/fixture-campaign-office/sample-2027/app-104"
        app = {
            "IntakeKey": key,
            "Title": key,
            "SourceSnapshot": "fictional-worker-104",
            "CaseReference": "JMO-C-sample-2027-app-104",
            "RecordState": "Open",
            "StaffNote": "Interview already documented.",
        }
        with self.t.db() as db:
            app_id = db.execute(
                "INSERT INTO items(list,key,data) VALUES(?,?,?)", ("Applications", key, json.dumps(app))
            ).lastrowid
            for pref in self.profile["batch"]["applications"][0]["preferences"]:
                pref_key = f"{key}/pref/{pref['id']}"
                row = {
                    "IntakeKey": pref_key,
                    "SourceSnapshot": json.dumps(pref),
                    "ApplicationId": app_id,
                    "Service": pref["service"],
                    "Term": pref["term"],
                }
                db.execute(
                    "INSERT INTO items(list,key,data) VALUES(?,?,?)",
                    ("Preferences", pref_key, json.dumps(row)),
                )
        before = self.t.rows("Preferences")
        legacy = self.campaign()
        self.assertEqual(legacy["status"], "Succeeded", legacy)
        self.assertEqual(legacy["results"][0]["applicationId"], app_id)
        self.assertEqual(self.t.rows("Preferences"), before)
        corrected = self.campaign(self.revision_file(2))
        self.assertEqual(corrected["results"][0]["applicationId"], app_id)
        self.assertEqual(self.t.rows("Applications")[0]["StaffNote"], app["StaffNote"])

    def test_missing_admitted_application_is_held_instead_of_recreated(self):
        self.assertEqual(self.campaign()["status"], "Succeeded")
        with self.t.db() as db:
            db.execute("DELETE FROM items WHERE list='Applications'")
        result = self.campaign(self.revision_file(2))
        self.assertEqual(result["status"], "Failed", result)
        self.assertFalse(self.t.rows("Applications"))
        self.assert_campaign_current(1, "active", ["term-1", "term-2"])

    def test_new_campaign_scope_or_absent_record_does_not_withdraw_existing_case(self):
        self.assertEqual(self.campaign()["status"], "Succeeded")
        batch = self.revision_file(2, state="withdrawn")
        self.assertEqual(self.campaign(batch | {"facility": "wrong-facility"})["status"], "Failed")
        original = self.profile["batch"]["applications"][0]
        other = copy.deepcopy(original)
        other.update(id="app-105", workerRef="fictional-worker-105")
        self.assertEqual(
            self.campaign(applications=[other], batchId="other-records-only")["status"], "Succeeded"
        )
        first = next(row for row in self.t.rows("CampaignRecords") if row["IntakeKey"].endswith("/app-104"))
        self.assertEqual(first["CampaignState"], "active")
        self.assertEqual(first["CurrentRevision"], 1)

    def test_microsoft_action_limits_and_control_graph(self):
        def check_flow(number, definition, *, native_connector_shapes=False):
            names = set()

            def walk(actions, depth=1, in_loop=False):
                for name, action in actions.items():
                    self.assertNotIn(name, names)
                    names.add(name)
                    self.assertLessEqual(depth, 8, (number, name, depth))
                    self.assertTrue(set(action.get("runAfter", {})) <= set(actions), (number, name))
                    self.assertFalse(in_loop and action["type"] == "Terminate", (number, name))
                    inputs = action.get("inputs", {})
                    if native_connector_shapes and action["type"] == "ParseJson":
                        self.assertNotIn('"pattern":', json.dumps(inputs["schema"]), (number, name))
                        self.assertEqual(inputs["schema"].get("type", "object"), "object", (number, name))
                    if native_connector_shapes and name == "Request_actor":
                        self.assertEqual(set(inputs["content"]), {"email"}, number)
                    if (
                        native_connector_shapes
                        and action["type"] == "OpenApiConnection"
                        and inputs["host"]["operationId"] == "PostItem"
                    ):
                        self.assertEqual(
                            set(inputs["parameters"]), {"dataset", "table", "item"}, (number, name)
                        )
                        self.assertIn("IntakeKey", inputs["parameters"]["item"])
                    loop = in_loop or action["type"] in ("Foreach", "Until")
                    walk(action.get("actions", {}), depth + 1, loop)
                    walk(action.get("else", {}).get("actions", {}), depth + 1, loop)

            def check_expressions(value):
                if isinstance(value, dict):
                    for entry in value.values():
                        check_expressions(entry)
                elif isinstance(value, list):
                    for entry in value:
                        check_expressions(entry)
                elif isinstance(value, str) and value.startswith("@"):
                    self.assertLessEqual(len(value), 8192, number)
                    expression(value[1:])

            check_expressions(definition)
            walk(definition["actions"])
            self.assertLessEqual(len(names), 500, number)

        for number, definition in self.flows.items():
            check_flow(number, definition)

        # The file-based rehearsal can use historical packages, whose connector
        # shapes are intentionally frozen. Qualify the current builders separately.
        definitions = {number: recruitment.recruitment(number) for number in recruitment.TITLES}
        definitions.update({8: flows.forms(), 10: campaign.campaign(), 11: casework.casework()})
        self.assertEqual(set(definitions), set(range(1, 12)))
        for number, (trigger, actions, _) in definitions.items():
            check_flow(number, {"trigger": trigger, "actions": actions}, native_connector_shapes=True)

    def test_packaged_flow_identities_and_connector_scope(self):
        self.assertEqual(sorted(self.flows), list(range(1, 12)))
        baseline = next(BASE.glob("*.zip"))
        with ZipFile(baseline) as z0, ZipFile(self.package) as z1:
            self.assertIsNone(z1.testzip())
            for name in z0.namelist():
                if name.startswith("Workflows/") and name.endswith(".json"):
                    self.assertNotEqual(z1.read(name), z0.read(name), name)
            self.assertNotIn("default-0b65", json.dumps(self.flows))
        for number in self.flows:
            allowed = (
                {"shared_sharepointonline", "shared_microsoftforms"}
                if number == 8
                else {"shared_sharepointonline"}
            )
            self.assertEqual(self.t.connector_ids(self.flows[number]), allowed)
