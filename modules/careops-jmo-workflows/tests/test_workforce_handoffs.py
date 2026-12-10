"""Current-revision CareOps and receiving-team handoffs with fictional records."""

import json
import unittest

from intake.approve_handoff import reconcile, request
from intake.commencement import readiness


CASE = dict(applicationId=3, caseReference="JMO-DEMO-3", assignmentRef="TERM-A",
            service="demo-service", term="term-1", role="example-role",
            decisionEdition="edition-2", decisionEvidenceHash="a" * 64)
AS_OF = "2026-12-01T08:00:00Z"
EARLIER = "2026-12-01T06:00:00Z"
RULES = {"role": CASE["role"], "edition": "example-v1", "authorityRef": "fictional-role-rules",
         "additionalGates": [{"name": "payroll", "owner": "HR payroll"}, {"name": "role check", "owner": "Medical administration"}]}
MANAGER = {"displayName": "Fictional manager", "email": "manager@example.invalid"}
DELEGATE = {"displayName": "Fictional delegate", "email": "delegate@example.invalid"}
ROUTE = {"service": CASE["service"], "term": CASE["term"], "version": "fictional-v1",
         "packetSite": "https://example.invalid/sites/fictional", "authorityRef": "fictional-delegation", "validFrom": "2026-11-01T00:00:00Z",
         "validUntil": "2027-01-01T00:00:00Z", "delegate": DELEGATE}


def event(purpose, state, sequence=2, dependency=4):
    stem = "decision/3/demo-service/term-1" if purpose == "decision" else f"work/3/{purpose}/demo-service/term-1/main"
    return dict(ApplicationId=3, CaseReference=CASE["caseReference"], Stream=stem, IntakeKey=f"{stem}/{sequence}",
                Sequence=sequence, State=state, AuthorityRef="fictional-duty", EvidenceEdition=CASE["decisionEdition"],
                EvidenceRef="example-packet", EvidenceHash=CASE["decisionEvidenceHash"], Actor=MANAGER["email"],
                Service=CASE["service"], Term=CASE["term"], OccurredUtc=EARLIER, ReceiptRef=f"example-{purpose}",
                Packet=json.dumps({"decision": 2, "dependency": dependency}))


def receipt(gate, owner, outcome="confirmed", revision=1):
    return dict(caseReference=CASE["caseReference"], assignmentRef=CASE["assignmentRef"], ruleEdition=RULES["edition"],
                gate=gate, owner=owner, outcome=outcome, receiptRef=f"example-{gate}-{revision}", occurred=EARLIER, revision=revision)


class CommencementTests(unittest.TestCase):
    def setUp(self):
        self.events = [event("decision", "approved"), event("offer", "accepted", sequence=4),
                       *(event(p, "completed") for p in ("contract", "orientation", "access")),
                       event("managerhandoff", "confirmed")]
        self.payroll = receipt("payroll", "HR payroll")
        self.role = receipt("role check", "Medical administration")
        self.start = receipt("actual start", "Receiving manager")

    def project(self, rows, **extra):
        packet = dict(case=CASE, events=self.events, rules=RULES, receipts=rows, as_of=AS_OF)
        return readiness(**(packet | extra))

    def test_across_receiving_owners_and_dispositions(self):
        self.assertEqual(self.project([])["outstanding"], ["payroll", "role check"])
        ok = [self.payroll, self.role]
        self.assertEqual(self.project(ok)["status"], "Ready, awaiting actual start")
        self.assertEqual(self.project([*ok, self.start, self.start])["status"], "Commenced")
        wrong = [self.payroll | {"assignmentRef": "NOT-THIS-TERM"}, self.role]
        self.assertEqual(self.project(wrong)["outstanding"], ["payroll"])
        self.assertEqual(self.project([self.start])["status"], "Start reported with outstanding gates")
        late = self.project([self.payroll | {"occurred": "2026-12-01T07:00:00Z"}, self.role, self.start])
        self.assertEqual(late["status"], "Start reported with outstanding gates")
        self.assertEqual(late["unconfirmedAtStart"], ["payroll"])
        for state in ["deferred", "withdrawn"]:
            view = self.project([*ok, receipt("case disposition", "Medical workforce", state)])
            self.assertEqual(view["status"], state.title())
            self.assertIsNone(view["actualStartReceipt"])

    def test_stale_wrong_owner_and_duplicate_evidence(self):
        self.assertIn("role check", self.project([self.role | {"validUntil": EARLIER}])["outstanding"])
        self.assertIn("payroll", self.project([self.payroll | {"occurred": "2029-01-01T00:00:00Z"}])["outstanding"])
        self.assertIn("contract", self.project([], events=[*self.events, event("contract", "completed", sequence=3, dependency=1)])["outstanding"])
        self.assertIn("offer acceptance", self.project([], case=CASE | {"decisionEdition": "superseded"})["outstanding"])
        with self.assertRaisesRegex(ValueError, "owner"):
            self.project([self.payroll | {"owner": "Unverified office"}])
        with self.assertRaisesRegex(ValueError, "conflicting"):
            self.project([self.payroll, self.payroll | {"outcome": "revoked"}])
        with self.assertRaisesRegex(ValueError, "same sequence"):
            self.project([], events=[*self.events, self.events[-1] | {"State": "delivered"}])


LINK = ROUTE["packetSite"] + "/lists/fictional/DispForm.aspx?ID=9"


class ApproveTests(unittest.TestCase):
    def setUp(self):
        self.row = event("decision", "recommended")
        self.packet = request(self.row, ROUTE, MANAGER, EARLIER, "fictional", b"t" * 32, LINK)
        self.decision = {"requestId": self.packet["request"]["requestId"], "decidedBy": DELEGATE,
                         "decidedAt": AS_OF, "outcome": "Approved", "approvalResponseId": "fictional-ack"}
    def test_revision_bound_request_and_replay(self):
        packet = request(self.row, ROUTE, MANAGER, EARLIER, "fictional", b"t" * 32, LINK)
        self.assertEqual(packet, self.packet)
        self.assertEqual(request(self.row, ROUTE, MANAGER, AS_OF, "fictional", b"t" * 32, LINK, prior=packet), packet)
        with self.assertRaisesRegex(ValueError, "existing provider request"):
            request(self.row, ROUTE | {"version": "revised"}, MANAGER, AS_OF, "fictional", b"t" * 32, LINK, prior=packet)
        self.assertNotIn(CASE["caseReference"], json.dumps(packet["request"]))
        result = reconcile(packet, self.decision, self.row, ROUTE)
        self.assertEqual(result["caseAction"], "delegate-approve")
        self.assertEqual(reconcile(packet, self.decision, self.row, ROUTE, result), result)
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            reconcile(packet, self.decision | {"comment": "changed"}, self.row, ROUTE, result)
        stale = reconcile(packet, self.decision, event("decision", "recommended", sequence=3), ROUTE)
        self.assertEqual((stale["disposition"], stale["caseAction"]), ("historical", None))
        self.assertEqual(reconcile(packet, self.decision, self.row, ROUTE | {"version":"later"})["disposition"], "historical")
    def test_actor_outcome_and_scope_boundaries(self):
        for change in ({"decidedBy": MANAGER}, {"outcome": "Returned"}, {"outcome": "Rejected"}, {"requestId": "wrong"}):
            with self.assertRaises(ValueError):
                reconcile(self.packet, self.decision | change, self.row, ROUTE)
        for link in ["http://example.invalid/item", "https://example.invalid/sites/other/item", LINK + "&access_" + "token=fictional"]:
            with self.assertRaisesRegex(ValueError, "permissioned"):
                request(self.row, ROUTE, MANAGER, EARLIER, "fictional", b"t" * 32, link)
        rejected = reconcile(self.packet, self.decision | {"outcome":"Rejected","comment":"fictional reason"}, self.row, ROUTE)
        self.assertEqual(rejected["caseAction"], "delegate-decline")
        for result in ("Failed", "Cancelled"):
            self.assertIsNone(reconcile(self.packet, self.decision | {"outcome": result}, self.row, ROUTE)["caseAction"])
        with self.assertRaises(ValueError):
            request(self.row, ROUTE | {"service": "another"}, MANAGER, EARLIER, "fictional", b"t" * 32, LINK)
