"""Routes for governance: `/api/v1/stage22/...` and the pages under `/governance`. The rules live in the stage files."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

from meridian.core import exports
from meridian.core.approvals import Identity
from meridian.stages import s22_applicability
from meridian.stages.s22_config import GROUP, candidate, fixture
from meridian.stages.s22_release import Governance
from meridian.stages.s23_cases import InvalidRequest, NotFound
from meridian.web.pages22 import GovernanceSite

if TYPE_CHECKING:
    from meridian.web.server import App

PREFIX = "/governance"
SITE = GovernanceSite()
CASE, ASSET = r"(CASE-\d{6})", r"(AST-\d{6})"
WHOLE = ("cases", "passed", "days")


def attach(app: App) -> None:
    app.governance = Governance(app.db)


def site(app: App) -> GovernanceSite:
    return SITE


def lands(who: Identity) -> bool:
    return who.tenant == GROUP


def fields(body: dict[str, Any], *need: str, extra: tuple[str, ...] = ()) -> dict[str, Any]:
    missing, unknown = [k for k in need if k not in body], sorted(set(body) - set(need) - set(extra))
    if missing or unknown:
        raise InvalidRequest("; ".join([f"missing {k}" for k in missing] + [f"unknown field {k}" for k in unknown]))
    for k, v in body.items():
        fine = type(v) is bool if k in FLAGS else type(v) is int if k in WHOLE else isinstance(v, str) and len(v) <= 600
        if not fine:
            raise InvalidRequest(f"{k} has the wrong type or is too long")
    return body


FLAGS = ("human_review", "monitoring_plan", "access_revoked")


def submission(body: dict[str, Any]) -> dict[str, Any]:
    """The form asks for what changes. The system, its data and its host are the ones in the inventory."""
    f = fields(body, "action_key", "version", "change", "model", "tier", extra=FLAGS[:2])
    base = candidate("1.1.0")
    return {"version": f["version"], "change": f["change"], "tier": f["tier"], "system": base["system"],
            "datasets": base["datasets"], "vendor": base["vendor"],
            "artifacts": {**base["artifacts"], "model": f["model"]},
            "human_review": f.get("human_review", False), "monitoring_plan": f.get("monitoring_plan", False)}


def write(app: App, who: Identity, path: str, body: dict[str, Any]) -> dict[str, Any]:
    g, inv = app.governance, app.governance.inventory
    if path == "/submissions":
        return g.submit(who, body.get("action_key", ""), submission(body))
    if m := re.fullmatch(f"/submissions/{CASE}/(validate|release|resume)", path):
        return getattr(g, m[2])(who, m[1], **fields(body, "action_key"))
    if m := re.fullmatch(f"/submissions/{CASE}/review", path):
        return g.review(who, m[1], **fields(body, "action_key", "outcome", "reason"))
    if m := re.fullmatch(f"/submissions/{CASE}/test", path):
        f = fields(body, "action_key", "cases", "passed")
        version = g.store.case(m[1], "release")["body"]["version"]
        run = g.record_test(who, version, f"s22-app-{f['action_key'][:40]}", cases=f["cases"], passed=f["passed"],
                            rev="local app", test_set="payment-test-1.0")
        return {"run_id": run["run_id"], "state": g.store.state(m[1])}
    if m := re.fullmatch(f"/submissions/{CASE}/exceptions", path):
        return g.grant_exception(who, m[1], **fields(body, "item", "reason", "owner", "days"))
    if path == "/incidents":
        return g.open_incident(who, **fields(body, "action_key", "case_id", "severity", "source", "text"))
    if m := re.fullmatch(r"/incidents/(INC-\d{6})/close", path):
        return g.close_incident(who, m[1], **fields(body, "action_key", "note"))
    if path == "/findings":
        return g.open_finding(who, **fields(body, "about", "severity", "text"))
    if m := re.fullmatch(r"/findings/(FND-\d{6})/resolve", path):
        return g.resolve_finding(who, m[1], **fields(body, "cause", "fix"))
    if path == "/tools/unapproved":
        return inv.report_tool(who, **fields(body, "action_key", "name", "used_for"), datasets=[])
    if m := re.fullmatch(f"/tools/{CASE}/step", path):
        return inv.step_tool(who, m[1], **fields(body, "action_key", "step", "note"))
    if m := re.fullmatch(f"/assets/{ASSET}/rights", path):
        return g.record_right(who, m[1], **fields(body, "status", "basis", extra=("until",)))
    if m := re.fullmatch(f"/assets/{ASSET}/retire", path):
        f = fields(body, "action_key", extra=("access_revoked",))
        kept = fixture("inventory")["archive"]
        return inv.retire(who, m[1], f["action_key"], kept["answers"] if kept["asset_id"] == m[1] else [],
                          f.get("access_revoked", False))
    if path == "/monitoring-round":
        fields(body)
        return {"checked": g.check_live(who)}
    raise NotFound("no such address")


def api(app: App, method: str, path: str, query: dict[str, str], body: dict[str, Any], who: Identity) \
        -> tuple[int, dict[str, Any]]:
    g = app.governance
    if method == "POST":
        with app.write_lock:
            out = write(app, who, path, body)
            return 200 if out.get("replayed") else 201, {"state": "saved", **out}
    g.store.allow(who, "read")
    if path == "/submissions":
        return 200, {"submissions": [g.view(who, c["case_id"]) for c in g.store.cases("release")]}
    if m := re.fullmatch(f"/submissions/{CASE}", path):
        return 200, g.view(who, m[1])
    if path == "/inventory":
        on = query.get("on")
        return 200, {"assets": g.inventory.all(on), "decision_rights": g.decision_rights(on)}
    if path == "/export":
        got = exports.read(22, allow_stand_ins=True)
        if got["problems"]:
            raise NotFound("The Stage 22 export is missing. Run `python -m meridian demo` first.")
        return 200, got["records"]
    raise NotFound("no such address")


def page(app: App, path: str, query: dict[str, str], who: Identity) -> str:
    g = app.governance
    g.store.allow(who, "open a page")
    if m := re.fullmatch(f"/governance/case/{CASE}", path):
        return SITE.case(g.view(who, m[1]), who)
    if path in ("/governance", "/governance/queue"):
        views = [g.view(who, c["case_id"]) for c in g.store.cases("release")]
        return SITE.home(g, views, who) if path == "/governance" else SITE.queue(g, views, who)
    if path == "/governance/intake":
        return SITE.intake(who)
    if path == "/governance/inventory":
        return SITE.inventory(g, who)
    if path == "/governance/applicability":
        return SITE.applicability(s22_applicability.check(fixture("applicability")["rows"], g.store.now()[:10]), who)
    if path == "/governance/retire":
        return SITE.retire(g, who)
    raise NotFound("There is no page at this address.")
