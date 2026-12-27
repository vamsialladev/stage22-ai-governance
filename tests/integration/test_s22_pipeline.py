"""The whole Stage 22 run, its scenarios, its API and its snapshot."""

from __future__ import annotations

import http.client
import json
import threading

import pytest
from helpers import copy_db

from meridian.stages import s22_pipeline, s22_scenarios
from meridian.web import server, snapshot

API = "/api/v1/stage22"


def test_the_story_from_blocked_to_running_again(demo22_run):
    a, b, other = (demo22_run[0][k] for k in ("first", "second", "other"))
    assert a["blocked_by"] == ["data_rights"] and a["after_the_right"] == "ready"
    assert (a["after_the_incident"], a["state"]) == ("paused", "released")
    assert "took no part" in a["own_approval"] and "still open" in a["early_close"]
    assert b["blocked_by"] == ["assurance"] and b["state"] == "refused"
    assert b["verdict"]["overall"] == {"passed": 98, "cases": 100}
    assert b["verdict"]["critical"] == {"passed": 8, "cases": 10}
    assert other["tools"] == {"Free note summarizer": "removed", "Payment date finder": "onboarded"}
    assert demo22_run[0]["problems"] == []


def test_scenarios_04_05_06(demo22_run):
    s = demo22_run[0]["scenarios"]
    assert (s["passed"], s["total"]) == (3, 3), [r["differences"] for r in s["results"]]
    assert [r["scenario"] for r in s["results"]] == ["04", "05", "06"]


def test_an_incident_here_stops_stage24s_agent(demo22_run, monkeypatch):
    monkeypatch.setenv("MERIDIAN_OUT", str(demo22_run[1]))
    d = s22_scenarios.pause_drill()
    assert d == demo22_run[0]["drill"]
    assert (d["agent_before"], d["agent_status"], d["agent_after_the_pause"], d["agent_after_reinstating"]) == (
        "allowed", "suspended", "Refused", "allowed")


def test_a_second_run_on_the_same_database_is_refused(demo22_run, tmp_path, monkeypatch):
    monkeypatch.setenv("MERIDIAN_OUT", str(tmp_path))
    with pytest.raises(RuntimeError, match="already run"):
        s22_pipeline.demo(copy_db(demo22_run[2], tmp_path / "x.db"))


def test_fresh_start_leaves_every_version_to_people(demo22_run, tmp_path, monkeypatch):
    """The live demo in the walkthrough. It needs no other stage in the database, only the published exports."""
    monkeypatch.setenv("MERIDIAN_OUT", str(demo22_run[1]))
    db = tmp_path / "fresh.db"
    assert s22_pipeline.fresh(db) == 13
    g = s22_pipeline.open_office(db)
    assert g.store.cases("release") == g.store.cases("tool") == [] and g.policy()["version"] == "release-policy-1.0"
    g.db.close()
    with pytest.raises(RuntimeError, match="already run"):
        s22_pipeline.fresh(db)


def test_snapshot_is_clean_and_read_only(demo22_run, monkeypatch):
    monkeypatch.setenv("MERIDIAN_OUT", str(demo22_run[1]))
    files = snapshot.build_22(demo22_run[2])
    assert snapshot.scan(files) == [] and "case-CASE-220002.html" in files
    assert not any("<form" in t for n, t in files.items() if n.endswith(".html"))
    assert "verdicts come from Stage 29" in files["index.html"] and "8 of 10" in files["index.html"]
    assert "SIMULATED ONLY" not in files["index.html"]


def test_the_documents_match_the_results(demo22_run, monkeypatch):
    from meridian.stages import s22_docs
    monkeypatch.setenv("MERIDIAN_OUT", str(demo22_run[1]))
    for name, text in s22_docs.build().items():
        assert (s22_docs.FOLDER / name).read_text(encoding="utf-8") == text, f"run the docs command: {name}"


@pytest.fixture
def ask(demo22_run, demo28_run, tmp_path, monkeypatch):
    monkeypatch.setenv("MERIDIAN_OUT", str(demo22_run[1]))
    db = copy_db(demo28_run[2], tmp_path / "api.db")
    g = s22_pipeline.open_office(db)
    s22_pipeline.set_up(g)
    g.db.close()
    srv = server.make_server(db)
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    def go(method, path, user, body=None):
        c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=20)
        headers = {"X-Meridian-User": user, **({"Content-Type": "application/json"} if body is not None else {})}
        where = (API + path).replace("/stage22/..", "")
        c.request(method, where, json.dumps(body) if body is not None else None, headers)
        r = c.getresponse()
        out = (r.status, json.loads(r.read()))
        c.close()
        return out
    yield go
    srv.shutdown()
    srv.server_close()
    app = srv.RequestHandlerClass.app
    app.desk.provider.close()
    app.db.close()


NEW = {"action_key": "a:1", "version": "1.1.0", "change": "Adds a model that suggests the dispute reason",
       "model": "reason-model-a (simulated)", "tier": "elevated", "human_review": True, "monitoring_plan": True}


def test_the_api_refuses_what_the_rules_refuse(ask):
    assert ask("POST", "/submissions", "u-group-risk", NEW)[0] == 403
    assert ask("POST", "/submissions", "u-analyst-1", NEW)[0] == 403
    for bad in ({k: v for k, v in NEW.items() if k != "version"}, {**NEW, "version": 7}, {**NEW, "human_review": "yes"},
                {**NEW, "extra": "x"}):
        assert ask("POST", "/submissions", "u-group-eng", bad)[0] == 400, bad
    status, made = ask("POST", "/submissions", "u-group-eng", NEW)
    assert status == 201 and ask("POST", "/submissions", "u-group-eng", NEW)[0] == 200
    at = f"/submissions/{made['case_id']}"
    ask("POST", f"{at}/test", "u-group-eng", {"action_key": "a:2", "cases": 100, "passed": 98})
    assert ask("POST", f"{at}/validate", "u-group-eng", {"action_key": "a:3"})[1]["open"] == ["data_rights"]
    yes = {"action_key": "a:4", "outcome": "approved", "reason": "All of it was checked"}
    assert ask("POST", f"{at}/review", "u-group-risk", yes)[0] == 409
    right = {"status": "current", "basis": "Confirmed in writing (simulated)", "until": "2027-06-30T00:00:00Z"}
    assert ask("POST", "/assets/AST-220003/rights", "u-group-eng", right)[0] == 201
    assert ask("POST", f"{at}/review", "u-group-eng", {**yes, "action_key": "a:5"})[0] == 403
    assert ask("POST", f"{at}/release", "u-group-ops", {"action_key": "a:6"})[0] == 409
    assert ask("POST", f"{at}/review", "u-group-risk", {**yes, "action_key": "a:7"})[0] == 201
    assert ask("POST", f"{at}/release", "u-group-ops", {"action_key": "a:8"})[1]["state"] == "released"
    hit = ask("POST", "/incidents", "u-group-ops", {
        "action_key": "a:9", "case_id": made["case_id"], "severity": "critical", "source": "monitoring",
        "text": "Three wrong letters"})[1]
    assert hit["state"] == "paused"
    assert ask("POST", f"/incidents/{hit['incident_id']}/close", "u-group-risk",
               {"action_key": "a:10", "note": "It looks fine"})[0] == 409
    view = ask("GET", at, "u-group-audit")[1]
    assert view["verdict"] == "Pause and review" and view["open"] == ["findings"]


def test_the_api_reads_and_its_unknown_addresses(ask):
    assert ask("GET", "/export", "u-group-audit")[0] == 200
    assert ask("GET", "/inventory", "u-group-comm")[1]["decision_rights"]["approves"] == "u-group-risk"
    assert ask("GET", "/submissions", "u-reviewer-1")[0] == 403
    assert ask("GET", "/submissions/CASE-999999", "u-group-risk")[0] == 404
    assert ask("GET", "/nothing", "u-group-risk")[0] == 404 and ask("POST", "/nothing", "u-group-risk", {})[0] == 404
