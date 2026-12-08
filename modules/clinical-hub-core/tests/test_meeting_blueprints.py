"""Reproducible multi-forum contract tests: fictional sources only."""
import copy
from scripts.meeting_blueprints import compile_meeting_portfolio


def forum(ref, register):
    return {"forum_ref": ref, "profile_revision": "rev-1", "display_name": ref,
            "register_ref": register, "template_ref": "template-standard",
            "agenda_sections": ["standing", "new"], "control_keys": ["papers", "actions"],
            "capabilities": ["prepare", "compare_calendar"]}


def test_two_forums_share_templates_but_not_identity():
    source = [forum("medication", "decisions-register"), forum("quality", "decisions-register")]
    before = copy.deepcopy(source)
    result = compile_meeting_portfolio(source)
    assert result["state"] == "review_only"
    assert len(result["forums"]) == 2
    assert result["forums"][0]["namespace"] != result["forums"][1]["namespace"]
    assert {x["register_ref"] for x in result["forums"]} == {"decisions-register"}
    assert source == before
    assert compile_meeting_portfolio(list(reversed(source)))["sha256"] == result["sha256"]


def test_duplicate_forum_and_invalid_revision_refused():
    assert compile_meeting_portfolio([forum("quality", "r"), forum("quality", "r")])["state"] == "blocked"
    f = forum("quality", "r")
    f["profile_revision"] = ""
    assert compile_meeting_portfolio([f])["state"] == "blocked"


def test_premium_and_unknown_bindings_refused():
    f = forum("quality", "r")
    f["capabilities"].append("copilot")
    assert compile_meeting_portfolio([f])["state"] == "blocked"
    f = forum("quality", "r")
    f["native_binding"] = "example"
    assert compile_meeting_portfolio([f])["state"] == "blocked"


def test_configuration_never_issues_decisions_or_tasks():
    result = compile_meeting_portfolio([forum("quality", "r")])
    assert result["forums"][0]["automations"] == ["preflight", "carry_forward_review", "calendar_compare"]
    assert result["forums"][0]["create_actions"] is False
    assert result["forums"][0]["issue_minutes"] is False
    assert result["native_write_authorised"] is False
    assert result["premium_required"] is False and result["copilot_required"] is False
    assert result["core_connectors"] == ["sharepoint", "office365_outlook", "planner_basic_optional"]


def test_nine_committee_starters_share_workflow_not_identity():
    from scripts.meeting_blueprints import compile_committee_starters
    names = ["clinical-hub"] + [f"nsqhs-{n:02d}" for n in range(1, 9)]
    selections = [{"starter": name, "forum_ref": f"fictional-{name}",
                   "profile_revision": "rev-1", "register_ref": "fictional-register",
                   "template_ref": "fictional-template"} for name in names]
    before = copy.deepcopy(selections)
    result = compile_committee_starters(selections)
    assert result["state"] == "review_only"
    assert len(result["forums"]) == 9
    assert len({f["namespace"] for f in result["forums"]}) == 9
    assert {f["template_ref"] for f in result["forums"]} == {"fictional-template"}
    assert all(f["automations"] == ["preflight", "carry_forward_review", "calendar_compare"]
               for f in result["forums"])
    assert all(not f["create_actions"] and not f["issue_minutes"] for f in result["forums"])
    assert result["native_write_authorised"] is False
    assert result["premium_required"] is False and result["copilot_required"] is False
    assert result["sha256"] == compile_committee_starters(list(reversed(selections)))["sha256"]
    assert selections == before


def test_starter_can_be_reused_but_native_binding_and_duplicates_are_refused():
    from scripts.meeting_blueprints import compile_committee_starters
    first = {"starter": "nsqhs-04", "forum_ref": "fictional-medicine-a",
             "profile_revision": "rev-1", "register_ref": "fictional-register",
             "template_ref": "fictional-template"}
    second = dict(first, forum_ref="fictional-medicine-b")
    result = compile_committee_starters([first, second])
    assert result["state"] == "review_only"
    assert len({f["namespace"] for f in result["forums"]}) == 2
    for invalid in ([], [dict(first, starter="unknown")], [dict(first, native_binding="x")],
                    [first, first], [dict(first, starter=[])], [dict(first, register_ref="")]):
        assert compile_committee_starters(invalid)["state"] == "blocked"
