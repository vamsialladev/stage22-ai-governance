"""Stage 22's rules. "Never" claims are tested with a second worker, and every limit at its exact figure."""

from __future__ import annotations

import json
import random
import sqlite3
import threading
from datetime import date

import pytest

from meridian import paths
from meridian.core import evidence
from meridian.core.approvals import Identity, RoleViolation, SeparationViolation, TenantViolation
from meridian.core.clock import SimClock
from meridian.stages import s22_applicability, s22_gate, s22_inputs
from meridian.stages.s22_config import DISCLAIMER, candidate, check_claims, fixture
from meridian.stages.s22_pipeline import approve, people, restore_rights, set_up, submit
from meridian.stages.s22_release import Governance
from meridian.stages.s22_store import Blocked, InvalidRequest, InvalidState, NotFound
from meridian.stages.s23_config import identify
from meridian.stages.s23_pipeline import open_store
from meridian.web.pages22 import GovernanceSite

P = people()
NOTES, PAYMENTS, HOST, BOT, HELP = (f"AST-22000{n}" for n in (3, 4, 5, 6, 7))


@pytest.fixture
def g(db):
    out = Governance(db)
    set_up(out)
    return out


@pytest.fixture
def live(g):
    i = approve(g)
    g.release(P["operator"], i, "t:release")
    return g, i


def open_checks(g, i):
    return [x["key"] for x in s22_gate.still_open(g.gate(g.store.case(i)))]


def report(g, i):
    out = g.open_incident(P["operator"], "t:i", i, "critical", "monitoring", "Three wrong letters went out")
    return out["incident_id"]


def fix(g, i):
    g.resolve_finding(P["engineer"], g.findings([i])[0]["finding_id"], "Two reasons in one note", "They go to a person")


def later(g, hours):
    g.store.clock.tick(hours * 60)


# A1: a good test is not enough ---------------------------------------------------------------------------------------

def test_98_percent_blocked_without_rights_evidence(g):
    i = submit(g, "1.1.0")
    got = g.validate(P["engineer"], i, "t:1")
    v = g.view(P["risk"], i)
    checks = {c["key"]: c for c in v["checks"]}
    assert checks["tests"]["ok"] and "98 of 100" in checks["tests"]["text"]
    assert got["open"] == ["data_rights"] and got["state"] == "blocked" and v["verdict"] == "Block release"
    assert "Dispute notes" in checks["data_rights"]["text"] and "does not say" in checks["data_rights"]["text"]
    with pytest.raises(InvalidState):
        g.release(P["operator"], i, "t:2")
    with pytest.raises(Blocked):
        g.review(P["risk"], i, "t:3", "approved", "The test is good enough")


def test_self_approval_fails_after_evidence_restored(g):
    i = submit(g, "1.1.0")
    restore_rights(g)
    assert g.validate(P["engineer"], i, "t:1")["state"] == "ready"
    other_role = Identity("u-group-eng", "Group engineering lead", "model_risk_officer", "t-group")
    for who in (P["engineer"], other_role):
        with pytest.raises(SeparationViolation):
            g.review(who, i, "t:2", "approved", "I built it myself")
    assert g.approval(i) is None and g.store.state(i) == "ready" and g.db.count("s22_refusals") == 2


def test_whoever_recorded_the_right_cannot_approve(g):
    i, r = submit(g, "1.1.0"), fixture("inventory")["restored"]
    g.record_right(P["audit"], NOTES, "current", r["basis"], r["until"])
    with pytest.raises(SeparationViolation):
        g.review(Identity("u-group-audit", "x", "model_risk_officer", "t-group"), i, "t:1", "approved", "Looks fine")


# A2: approved, stopped, and not closed too early ---------------------------------------------------------------------

def test_independent_approval_then_incident_pauses(live):
    g, i = live
    assert g.store.state(i) == "released" and g.view(P["risk"], i)["verdict"] == "Continue monitoring"
    out = g.open_incident(P["operator"], "t:i", i, "critical", "monitoring", "Three wrong letters went out")
    assert out["state"] == "paused" and g.view(P["risk"], i)["verdict"] == "Pause and review"
    again = g.open_incident(P["operator"], "t:i", i, "critical", "monitoring", "Three wrong letters went out")
    assert again["replayed"]
    assert len(g.incidents(i)) == 1
    with pytest.raises(Blocked):
        g.resume(P["operator"], i, "t:r")


def test_closure_refused_until_finding_resolved(live):
    g, i = live
    inc = report(g, i)
    with pytest.raises(InvalidState, match="still open"):
        g.close_incident(P["risk"], inc, "t:1", "It looks fine")
    fix(g, i)
    with pytest.raises(InvalidState, match="No test has passed since"):
        g.close_incident(P["risk"], inc, "t:2", "It looks fine")
    g.record_test(P["engineer"], "1.1.0", "bad", cases=100, passed=97, rev="t", test_set="s")
    with pytest.raises(InvalidState, match="No test has passed since"):
        g.close_incident(P["risk"], inc, "t:3", "It looks fine")
    g.record_test(P["engineer"], "1.1.0", "good", cases=100, passed=98, rev="t", test_set="s")
    assert g.close_incident(P["risk"], inc, "t:4", "Tested again")["state"] == "paused"
    assert g.resume(P["operator"], i, "t:5")["state"] == "released"


def test_the_fixer_cannot_close_the_incident(live):
    g, i = live
    inc = report(g, i)
    fix(g, i)
    g.record_test(P["engineer"], "1.1.0", "good", cases=100, passed=98, rev="t", test_set="s")
    with pytest.raises(SeparationViolation):
        g.close_incident(Identity("u-group-eng", "x", "model_risk_officer", "t-group"), inc, "t:c", "I fixed it")


def test_minor_incident_does_not_stop_the_version(live):
    g, i = live
    out = g.open_incident(P["operator"], "t:i", i, "minor", "monitoring", "A typing error in a label")
    assert out["state"] == "released"
    assert open_checks(g, i) == []


# A3: a tool nobody approved ------------------------------------------------------------------------------------------

def test_unapproved_tool_lifecycle(g):
    inv = g.inventory
    a = inv.report_tool(P["operator"], "t:a", "Free note summarizer", "Shortens notes", [NOTES])["case_id"]
    b = inv.report_tool(P["operator"], "t:b", "Payment date finder", "Finds a date", [PAYMENTS])["case_id"]
    with pytest.raises(InvalidState, match="comes limited"):
        inv.step_tool(P["audit"], a, "t:0", "removed", "Just take it away")
    for case in (a, b):
        for step in ("limited", "investigated", "guidance_sent"):
            inv.step_tool(P["audit"], case, f"{case}:{step}", step, "Written down")
    with pytest.raises(InvalidState, match="no current right"):
        inv.step_tool(P["audit"], a, "t:1", "onboarded", "Everybody likes it")
    with pytest.raises(SeparationViolation):
        inv.step_tool(Identity("u-group-ops", "x", "audit_lead", "t-group"), b, "t:2", "onboarded", "My own tool")
    inv.step_tool(P["audit"], a, "t:3", "removed", "Access is closed")
    inv.step_tool(P["audit"], b, "t:4", "onboarded", "It has an owner now")
    assert [e["state"] for e in g.store.history(a)] == ["registered", "limited", "investigated", "guidance_sent",
                                                        "removed"]
    assert g.store.state(b) == "onboarded" and "Payment date finder" in {x["name"] for x in inv.all()}
    assert "Free note summarizer" not in {x["name"] for x in inv.all()}


# The edges -----------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize(("passed", "cases", "mark", "ok"), [
    (98, 100, 9800, True), (97, 100, 9800, False), (95, 100, 9500, True), (94, 100, 9500, False), (99, 100, 9900, True),
    (979, 1000, 9800, False), (9799, 10000, 9800, False), (0, 0, 9800, False)])
def test_pass_mark_at_the_figure(passed, cases, mark, ok):
    assert s22_gate.reaches(passed, cases, mark) is ok


def test_pass_mark_agrees_with_fractions():
    from fractions import Fraction
    rnd = random.Random(20270104)
    for _ in range(3000):
        n = rnd.randint(1, 400)
        k, mark = rnd.randint(0, n), rnd.randint(1, 10000)
        assert s22_gate.reaches(k, n, mark) is (Fraction(k, n) >= Fraction(mark, 10000))


def test_the_latest_test_counts_and_not_the_best(g):
    i = approve(g)
    g.record_test(P["engineer"], "1.1.0", "worse", cases=100, passed=97, rev="t", test_set="s")
    assert open_checks(g, i) == ["tests"]


def test_exception_expiry_blocks_release(g):
    i = approve(g)
    g.inventory.put("t", {**g.inventory.get(HOST), "reviewed_until": g.store.now()}, "The review ended")
    assert open_checks(g, i) == ["vendor_review"]
    ends = g.grant_exception(P["audit"], i, "vendor_review", "The review is booked", "Risk manager", 14)["ends_at"]
    g.store.clock = SimClock(SimClock(ends).tick(-1))
    assert open_checks(g, i) == []
    g.store.clock = SimClock(ends)
    assert open_checks(g, i) == ["vendor_review"]
    with pytest.raises(Blocked, match="host"):
        g.release(P["operator"], i, "t:go")


def test_an_exception_that_ends_on_a_weekend_shows_up_in_the_round(g):
    i = approve(g)
    g.inventory.put("t", {**g.inventory.get(HOST), "reviewed_until": g.store.now()}, "The review ended")
    g.grant_exception(P["committee"], i, "vendor_review", "The review is booked", "Third-party risk manager", 5)
    g.release(P["operator"], i, "t:go")
    assert g.check_live(P["operator"]) == [{"case_id": i, "paused": False, "open": []}]
    assert date.fromisoformat(g.exceptions(i)[0]["ends_at"][:10]).weekday() == 5  # a Saturday
    later(g, 5 * 24 + 1)
    assert g.check_live(P["operator"]) == [{"case_id": i, "paused": False, "open": ["vendor_review"]}]


def test_exceptions_cannot_be_renewed_for_ever(g):
    """30 days in total for one check of one version, however they are split. The other check has its own 30."""
    i = submit(g, "1.1.0")

    def grant(days, item="vendor_review", why="The review is booked"):
        return g.grant_exception(P["audit"], i, item, why, "Third-party risk manager", days)
    grant(20)
    later(g, 19 * 24)
    grant(10, why="The review is late")
    with pytest.raises(InvalidState, match="already had 30 days"):
        grant(1, why="One more day")
    grant(30, "monitoring_plan")
    later(g, 60 * 24)
    with pytest.raises(InvalidState, match="already had 30 days"):
        grant(1)


def test_made_up_counts_and_rights_are_never_called_measured(g):
    """D-75: a made-up input is unverified, with the note that it is an assumption."""
    restore_rights(g)
    mine = evidence.all_records(g.db, "EV-2205")
    assert mine and all((e["status"], e["note"]) == ("unverified", "assumption") for e in mine)
    with pytest.raises(ValueError):
        evidence.store(g.db, {**{k: v for k, v in mine[0].items() if k not in ("validity", "validity_reason")},
                              "evidence_id": "EV-229999", "status": "measured"})


def test_what_an_exception_can_never_do(g):
    i = approve(g)
    for item in ("data_rights", "findings", "assurance", "tests", "approval", "human_review", "policy", "nonsense"):
        with pytest.raises(InvalidRequest):
            g.grant_exception(P["audit"], i, item, "We need it today", "Somebody else", 5)
    for days in (0, 31, True, 1.5):
        with pytest.raises(InvalidRequest):
            g.grant_exception(P["audit"], i, "vendor_review", "We need it today", "Somebody else", days)
    for user in ("u-group-eng", "u-group-risk"):  # the submitter and the reviewer, whatever role they show
        with pytest.raises(SeparationViolation):
            g.grant_exception(Identity(user, "x", "audit_lead", "t-group"), i, "vendor_review", "We need it",
                              "Somebody", 5)


def test_whoever_granted_an_exception_cannot_approve(g):
    i = submit(g, "1.1.0")
    restore_rights(g)
    g.grant_exception(P["audit"], i, "vendor_review", "The review is booked", "Third-party risk manager", 5)
    with pytest.raises(SeparationViolation):
        g.review(Identity("u-group-audit", "x", "model_risk_officer", "t-group"), i, "t:1", "approved", "Looks fine")


# What an approval covers ---------------------------------------------------------------------------------------------

def test_version_bound_approval(g):
    approve(g)
    j = submit(g, "1.2.0")
    assert "approval" in open_checks(g, j) and "assurance" in open_checks(g, j)
    changed = {**candidate("1.1.0"), "artifacts": {**candidate("1.1.0")["artifacts"], "model": "another"}}
    with pytest.raises(InvalidState, match="needs a new version"):
        g.submit(P["engineer"], "t:x", changed)


def test_policy_change_requires_re_review(g):
    i = approve(g)
    g.set_policy(P["committee"], "release-policy-1.1", "A new review date", review_by="2027-08-01T00:00:00Z")
    assert open_checks(g, i) == ["approval"] and "policy changed" in g.standing(g.store.case(i))
    with pytest.raises(Blocked):
        g.release(P["operator"], i, "t:1")
    g.review(P["risk"], i, "t:2", "approved", "Read again under the new policy")
    assert g.release(P["operator"], i, "t:3")["state"] == "released"


def test_policy_change_while_live_asks_for_a_review_and_does_not_stop_it(live):
    g, i = live
    g.set_policy(P["committee"], "release-policy-1.1", "A new review date", review_by="2027-08-01T00:00:00Z")
    assert g.check_live(P["operator"]) == [{"case_id": i, "paused": False, "open": ["approval"]}]
    g.review(P["risk"], i, "t:again", "approved", "Read again under the new policy")
    assert g.store.state(i) == "released" and open_checks(g, i) == []


def test_an_approval_ends_and_a_policy_runs_out(g):
    i = approve(g)
    end = g.approval(i)["expires_at"]
    g.store.clock = SimClock(SimClock(end).tick(-1))
    assert g.standing(g.store.case(i)) == "valid"
    g.store.clock = SimClock(end)
    assert "expired" in g.standing(g.store.case(i))
    g.store.clock = SimClock("2027-07-01T00:00:00Z")
    assert "policy" in open_checks(g, i)


def test_refused_is_final_for_that_version(g):
    i = submit(g, "1.2.0")
    g.validate(P["engineer"], i, "t:1")
    g.review(P["risk"], i, "t:2", "refused", "The critical cases miss their floor")
    for call in (lambda: g.review(P["risk"], i, "t:3", "approved", "I changed my mind"),
                 lambda: g.validate(P["engineer"], i, "t:4"), lambda: g.release(P["operator"], i, "t:5")):
        with pytest.raises(InvalidState):
            call()


# Things that change after the release --------------------------------------------------------------------------------

def test_rights_withdrawn_after_release_pauses(live):
    g, i = live
    right = g.inventory.right(NOTES)
    told = []
    g.on_pause = told.append
    g.record_right(P["audit"], NOTES, "withdrawn", "The privacy lead took the permission back")
    assert g.store.state(i) == "paused" and told == ["The privacy lead took the permission back"]
    assert evidence.get(g.db, g.inventory.evidence_id(right))["validity"] == "withdrawn"
    restore_rights(g)
    with pytest.raises(Blocked, match="needs a new review"):
        g.resume(P["operator"], i, "t:1")
    g.review(P["risk"], i, "t:2", "approved", "The new permission is on record")
    assert g.resume(P["operator"], i, "t:3")["state"] == "released"


def test_a_right_that_runs_out_pauses_at_the_next_round(live):
    g, i = live
    until = g.inventory.right(NOTES)["until"]
    g.store.clock = SimClock(SimClock(until).tick(-1))
    assert not any(x["paused"] for x in g.check_live(P["operator"]))
    g.store.clock = SimClock(until)
    assert g.check_live(P["operator"])[0]["paused"] and g.store.state(i) == "paused"


def test_a_serious_finding_stops_a_live_version_at_the_next_round(live):
    """Not at once: a finding is written down first, and the round acts on it."""
    g, i = live
    g.open_finding(P["audit"], NOTES, "serious", "Nobody can show who may read the notes")
    assert g.store.state(i) == "released" and open_checks(g, i) == ["findings"]
    assert g.check_live(P["operator"])[0]["paused"] and g.store.state(i) == "paused"


# Two workers ---------------------------------------------------------------------------------------------------------

def test_finding_opened_between_check_and_release(g):
    i = approve(g)
    other = Governance(open_store(g.db.path))
    try:
        assert open_checks(g, i) == []  # the first worker looks, and then the second one writes
        other.open_finding(P["audit"], NOTES, "serious", "Nobody can show who may read the notes")
        with pytest.raises(Blocked, match="FND-220001"):
            g.release(P["operator"], i, "t:go")
        assert g.store.state(i) == "approved" and g.store.history(i)[-1]["type"] == "release_refused"
    finally:
        other.db.close()


def test_an_incident_cannot_slip_into_the_moment_of_release(live):
    """The second worker reports while the first is between the check and the write. It has to wait, and then it stops
    the version. The version is never live with an incident that nobody acted on."""
    g, i = live
    g.open_incident(P["operator"], "t:i", i, "critical", "monitoring", "Three wrong letters went out")
    f = g.findings([i])[0]
    g.resolve_finding(P["engineer"], f["finding_id"], "Two reasons in one note", "Such notes go to a person")
    g.record_test(P["engineer"], "1.1.0", "good", cases=100, passed=98, rev="t", test_set="s")
    g.close_incident(P["risk"], f["incident_id"], "t:c", "Tested again")
    other, look, seen = Governance(open_store(g.db.path)), g.gate, {}
    worker = threading.Thread(target=lambda: other.open_incident(
        P["audit"], "t:late", i, "critical", "customer_complaint", "One more wrong letter"))

    def slow(case):
        items = look(case)
        worker.start()
        worker.join(0.3)
        seen["waits"] = worker.is_alive()
        return items
    g.gate = slow
    try:
        g.resume(P["operator"], i, "t:resume")
        worker.join(20)
        last = [e["type"] for e in g.store.history(i)][-3:]
        assert seen["waits"] and last == ["resumed", "incident_opened", "paused"]
    finally:
        other.db.close()


def test_the_same_request_twice_has_one_effect(g):
    i = approve(g)
    first, again = g.release(P["operator"], i, "t:go"), g.release(P["operator"], i, "t:go")
    assert (first["replayed"], again["replayed"]) == (False, True)
    assert [e["type"] for e in g.store.history(i)].count("released") == 1
    assert g.submit(P["engineer"], "demo:submit:1.1.0", candidate("1.1.0"))["replayed"]


def test_the_same_finding_right_or_exception_twice_has_one_effect(g):
    """These carry no action key. Sent again unchanged, they must not add a row or undo an approval."""
    i = approve(g)
    for _ in range(2):
        f = g.open_finding(P["audit"], i, "minor", "A typing mistake on the page")
        x = g.grant_exception(P["committee"], i, "monitoring_plan", "The plan is being printed", "Risk manager", 3)
        restore_rights(g)
    assert f["replayed"] and x["replayed"] and len(g.findings([i])) == len(g.exceptions(i)) == 1
    assert g.standing(g.store.case(i)) == "valid"
    g.resolve_finding(P["engineer"], f["finding_id"], "Written in a hurry", "Corrected on the page")
    assert "replayed" not in g.open_finding(P["audit"], i, "minor", "A typing mistake on the page")


# Stage 29's verdict --------------------------------------------------------------------------------------------------

def write_export(folder, rows, spoil=False, signed=True):
    import hashlib

    from meridian.stages.s29_assurance import sign
    folder.mkdir(parents=True)
    rows = [{k: v for k, v in r.items() if k != "signature"} for r in rows]
    text = json.dumps({"records": [{**r, "signature": sign(r) if signed else "0" * 64} for r in rows]})
    (folder / "release_verdicts.json").write_text(text + (" " if spoil else ""), encoding="utf-8")
    (folder / "manifest.json").write_text(json.dumps({
        "stage": 29, "schema_version": "1.0", "scenario_id": "SCN-FY27-BASE", "period": "FY2027", "currency": "USD",
        "files": [{"name": "release_verdicts.json", "sha256": hashlib.sha256(text.encode()).hexdigest()}]}))


def test_release_gate_reads_stage29_verdict_or_fixture(g, tmp_path, monkeypatch):
    monkeypatch.setenv("MERIDIAN_OUT", str(tmp_path / "empty"))
    i = approve(g)
    stand_in = s22_inputs.verdicts()
    assert stand_in["simulated_only"] and "SIMULATED ONLY" in str(g.gate(g.store.case(i)))
    rows = [{**r, "verdict": "refused", "reason": "The real check failed"} for r in stand_in["records"]]
    write_export(tmp_path / "exports" / "stage-29", rows)
    monkeypatch.setenv("MERIDIAN_OUT", str(tmp_path))
    text = str(g.gate(g.store.case(i)))
    assert "SIMULATED ONLY" not in text
    assert open_checks(g, i) == ["assurance"] and "The real check failed" in text


def test_a_broken_stage29_file_blocks_and_is_not_replaced(g, tmp_path, monkeypatch):
    i = approve(g)
    write_export(tmp_path / "exports" / "stage-29", s22_inputs.verdicts()["records"], spoil=True)
    monkeypatch.setenv("MERIDIAN_OUT", str(tmp_path))
    assert open_checks(g, i) == ["assurance"] and "checksum" in str(g.gate(g.store.case(i)))


def test_a_verdict_with_a_wrong_integrity_code_blocks(g, tmp_path, monkeypatch):
    """The checksum fits, because somebody corrected it too."""
    i = approve(g)
    write_export(tmp_path / "exports" / "stage-29", s22_inputs.verdicts()["records"], signed=False)
    monkeypatch.setenv("MERIDIAN_OUT", str(tmp_path))
    assert open_checks(g, i) == ["assurance"] and "integrity code" in str(g.gate(g.store.case(i)))


def test_a_verdict_for_another_build_does_not_count(g):
    g.verdicts = lambda: {"simulated_only": True, "problems": [], "records": [
        {**r, "artifact_hash": "0" * 64} for r in s22_inputs.verdicts()["records"]]}
    assert "assurance" in open_checks(g, submit(g, "1.1.0"))


# Inventory, retention, retirement, register --------------------------------------------------------------------------

def test_retirement_requires_closed_dependencies_and_findings(g):
    inv, files = g.inventory, [{"q": "a", "a": "b"}]
    f = g.open_finding(P["audit"], BOT, "minor", "Two answers are out of date")

    def retire(key, archive=files, revoked=True):
        return inv.retire(P["operator"], BOT, key, archive, revoked)
    with pytest.raises(InvalidState, match="help page"):
        retire("t:1")
    inv.drop_dependency(P["operator"], HELP, BOT, "It shows a phone number now")
    with pytest.raises(InvalidState, match="FND"):
        retire("t:2")
    g.resolve_finding(P["operator"], f["finding_id"], "Nobody owned them", "They go away with it")
    with pytest.raises(InvalidState, match="Access"):
        retire("t:3", revoked=False)
    with pytest.raises(InvalidState, match="archive"):
        retire("t:4", archive=[])
    done = retire("t:5")
    assert done["records"] == 1 and done["next_step"] and done["due"] > g.store.now() and retire("t:5")["replayed"]
    assert inv.get(BOT)["status"] == "retired"
    with pytest.raises(InvalidState, match="already retired"):
        retire("t:6")


def test_decision_rights_can_be_reconstructed(g):
    before = g.store.now()
    g.store.tick()
    g.assign("u-group-comm", "approves", "u-group-audit")
    assert g.decision_rights(before)["approves"] == "u-group-risk"
    assert g.decision_rights()["approves"] == "u-group-audit"
    assert set(g.decision_rights(before)) == {"recommends", "approves", "operates", "hears_appeals"}


def test_the_inventory_can_be_rebuilt_for_a_past_day(g):
    before = g.store.now()
    g.store.tick()
    g.inventory.set_retention(P["audit"], NOTES, 365, "The new limit is one year")

    def days(on=None):
        return next(a for a in g.inventory.all(on) if a["asset_id"] == NOTES)["contract"]["retention_days"]
    assert (days(before), days()) == (730, 365) and len(g.inventory.changes(NOTES)) == 2


def test_deletion_is_counted_again_afterwards(g):
    g.inventory.set_retention(P["audit"], NOTES, 365, "The new limit is one year")
    assert "NOTE-010" in g.inventory.too_old(NOTES) and "NOTE-009" not in g.inventory.too_old(NOTES)  # 366 and 365 days
    out = g.inventory.delete_old(P["operator"], NOTES)
    assert (out["deleted"], out["left_too_old"], g.db.count("s22_rows")) == (6, 0, 9)


def test_applicability_register_never_claims_certification():
    rows = fixture("applicability")["rows"]
    out = s22_applicability.check(rows, "2027-01-06")
    assert [r["status"] for r in out] == ["confirmed", "unverified", "unverified", "changed", "changed"]
    for r in out:
        read = r["status"] != "unverified"
        assert bool(r["maps_to"]) is bool(r["source_url"]) is bool(r["checked_on"]) is read
        assert read or "sold" in r["note"]
    page = GovernanceSite(static=True).applicability(out)
    assert "It replaced SR 11-7" in page and "2027-12-02" in page and page.count("read on 2026-12-25") == 3
    assert page.count("Not verified") == 2
    overdue = s22_applicability.check(rows, "2027-03-25")
    assert {r["status"] for r in overdue} == {"pending, not checked", "unverified"}
    assert not any(r["maps_to"] for r in overdue)
    with pytest.raises(ValueError):
        s22_applicability.check([{**rows[1], "note": ""}], "2027-01-06")
    full = {**rows[0], "version": "1.0", "source_url": "https://www.nist.gov/", "checked_on": "2027-01-05",
            "check_type": "primary", "reviewer": "Audit lead", "review_by": "2027-04-07", "maps_to": "The release gate"}
    assert s22_applicability.check([full], "2027-04-06")[0]["status"] == "confirmed"
    assert s22_applicability.check([full], "2027-04-07")[0]["maps_to"] is None  # the review is due
    for change in ({"check_type": "secondary"}, {"source_url": None}, {"reviewer": ""}, {"result": None}):
        assert s22_applicability.check([{**full, **change}], "2027-01-06")[0]["status"] == "pending, not checked"
    for word in ("ISO 42001 compliant", "We are certified", "Legally approved"):
        with pytest.raises(ValueError):
            s22_applicability.check([{**full, "maps_to": word}], "2027-01-06")
    assert check_claims(DISCLAIMER)


def test_four_verdicts():
    """The four verdicts, in the order in which the gate goes through them."""
    hold = dict.fromkeys(("tests", "data_rights", "human_review", "findings", "monitoring_plan"), True)

    def say(kind, **facts):
        return s22_gate.verdict(kind, not s22_gate.still_open(s22_gate.checks({**hold, **facts})))
    assert say("pre_release", approval=False) == "Block release"
    assert say("pre_release", approval=True) == "Eligible for sign-off"
    assert say("live", approval=True, findings=False) == "Pause and review"
    assert say("retirement", approval=True) == "Close inventory entry"


# Refusals ------------------------------------------------------------------------------------------------------------

def test_other_division_refused(g):
    i = approve(g)
    for user in ("u-analyst-1", "u-hosp-1", "u-cust-1", "u-operator-1"):
        for call in (lambda who: g.view(who, i), lambda who: g.release(who, i, "t:x"),
                     lambda who: g.review(who, i, "t:y", "approved", "Let me in please")):
            with pytest.raises(TenantViolation):
                call(identify(user))
    assert g.db.count("s22_refusals") == 12
    with pytest.raises(RoleViolation):
        g.release(P["engineer"], i, "t:z")


@pytest.mark.parametrize("change", [
    {"version": None}, {"version": ""}, {"datasets": []}, {"tier": "huge"}, {"tier": ["elevated"]},
    {"version": "x" * 21},
    {"change": "A certified model"}, {"surprise": 1}, {"vendor": "AST-220001"}, {"datasets": "AST-220003"}])
def test_invalid_submission_and_failed_dependency(g, change):
    with pytest.raises(InvalidRequest if "certified" not in str(change) else ValueError):
        g.submit(P["engineer"], "t:bad", {**candidate("1.1.0"), **change})
    assert g.store.cases("release") == []


def test_unknown_things_are_not_found(g):
    for call in (lambda: g.view(P["risk"], "CASE-999999"), lambda: g.inventory.get("AST-999999"),
                 lambda: g.submit(P["engineer"], "t:n", {**candidate("1.1.0"), "datasets": ["AST-999999"]})):
        with pytest.raises(NotFound):
            call()


def test_a_missing_upstream_export_is_listed_and_never_counted_as_fine(tmp_path):
    rows = s22_inputs.assets(s22_inputs.upstream(tmp_path))
    assert [r["status"] for r in rows] == ["not_readable"] * 3 and all(r["problems"] for r in rows)


def test_personal_details_are_removed_from_governance_notes(live):
    """Cleaned before anything is stored: the tables, the log and the text that stops another stage's agent."""
    g, i = live
    typed = "Ask pat@bakery.test or call 555-0142"
    hit = g.open_incident(P["operator"], "t:i", i, "critical", "monitoring", typed)
    assert g.open_incident(P["operator"], "t:i", i, "critical", "monitoring", typed)["replayed"]
    g.resolve_finding(P["engineer"], g.findings([i])[0]["finding_id"], typed, typed)
    g.record_test(P["engineer"], "1.1.0", "s22-again", cases=100, passed=98, rev="t", test_set="payment-test-1.0")
    g.close_incident(P["risk"], hit["incident_id"], "t:c", typed)
    g.record_right(P["engineer"], PAYMENTS, "withdrawn", typed)
    g.inventory.report_tool(P["operator"], "t:tool", "Side tool", typed, [])
    kept = json.dumps([[tuple(r) for r in g.db.rows(f"SELECT * FROM {t}")] for t in (  # noqa: S608
        "governance_events", "s22_incidents", "s22_findings", "s22_fixes", "s22_closures", "s22_rights", "s22_cases")])
    assert "pat@bakery.test" not in kept and "555-0142" not in kept and kept.count("[email removed]") >= 9


def test_history_cannot_be_changed(live):
    g, _ = live
    for sql in ("UPDATE s22_approvals SET outcome = 'refused'", "DELETE FROM governance_events",
                "UPDATE s22_rights SET status = 'current'", "DELETE FROM s22_policies"):
        with pytest.raises(sqlite3.IntegrityError), g.db.tx() as c:
            c.execute(sql)


def test_fixture_hashes_match_the_candidates():
    from meridian.core.ids import payload_hash
    ruled = {r["version"]: r["artifact_hash"] for r in s22_inputs.verdicts()["records"]}
    for c in fixture("candidates")["candidates"]:
        assert c["artifact_hash"] == payload_hash(c["artifacts"]) == ruled[c["version"]]
    assert json.loads((paths.ROOT / s22_inputs.STAND_IN).read_text(encoding="utf-8"))["label"] == "SIMULATED ONLY"
