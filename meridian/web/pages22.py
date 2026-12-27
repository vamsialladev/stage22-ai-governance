"""Pages for governance. Same rules as the other pages: `static=True` leaves out every form."""

from __future__ import annotations

from typing import Any

from meridian.core.approvals import Identity
from meridian.stages.s22_config import DISCLAIMER, config
from meridian.stages.s23_config import identities
from meridian.web.pages import Site, esc, table, when, words

STATES = {"submitted": "Submitted, not checked yet", "blocked": "Blocked", "ready": "Ready for an independent review",
          "approved": "Approved, not released", "refused": "Refused", "released": "Released (simulated)", "paused": "Paused",
          "registered": "Reported", "limited": "Limited to test data", "investigated": "Investigated",
          "guidance_sent": "Staff were told what is allowed", "removed": "Removed", "onboarded": "Taken in properly"}
EVENTS = {"submitted": "Submitted", "validated": "Checked", "reviewed": "Reviewed", "released": "Released", "release_refused": "Release refused",
          "exception_granted": "Exception granted", "paused": "Paused", "incident_opened": "Incident reported",
          "finding_resolved": "Finding resolved", "incident_closed": "Incident closed", "resumed": "Running again"}
CHECKS = {"tests": "Test", "data_rights": "Data rights", "human_review": "A person decides", "assurance": "Assurance verdict",
          "findings": "Findings and incidents", "policy": "Release policy", "monitoring_plan": "Monitoring plan",
          "vendor_review": "Review of the host", "approval": "Independent approval"}
NOTES = "AST-220003"  # the dataset whose right is uncertain in this story
RIGHTS = {"recommends": "Recommends", "approves": "Approves", "operates": "Operates", "hears_appeals": "Hears appeals"}
STEPS = {"registered": ("limited",), "limited": ("investigated",), "investigated": ("guidance_sent",), "guidance_sent": ("removed", "onboarded")}


def name(user_id: str) -> str:
    who = identities().get(user_id)
    return who.name if who else "The system"


class GovernanceSite(Site):
    brand = "Governance"
    nav = (("home", "Release"), ("queue", "Queue"), ("intake", "New version"), ("inventory", "Inventory"),
           ("applicability", "Outside rules"), ("retire", "Retirement"))
    home_path = "/governance"

    def __init__(self, static: bool = False):
        super().__init__(static)
        if static:
            self.nav = tuple(n for n in self.nav if n[0] != "intake")

    def url(self, page: str) -> str:
        if self.static:
            return "index.html" if page == "home" else f"{page.replace('/', '-')}.html"
        return "/governance" if page == "home" else f"/governance/{page}"

    def notice(self) -> str:
        return (f"Fictional bank, synthetic data. No AI model is called, and the test counts are made up. {DISCLAIMER} "
                + ("This is a recorded example: it is read-only." if self.static else "Runs on this computer only. People are simulated."))

    def form(self, api: str, title: str, text: str, button: str, here: str, inner: str = "", plain: bool = False,
             quiet: bool = False) -> str:
        if self.static:
            return ""
        return (f'<form class="panel" data-api="/api/v1/stage22/{api}"{" data-kind=plain" if plain else ""} data-done="Saved.">'
                f'<h2>{esc(title)}</h2><p>{text}</p>{inner}<button type="submit"{" class=quiet" if quiet else ""}>{esc(button)}</button>'
                f'<p role="status" aria-live="polite"></p><p><a data-reload hidden href="{self.url(here)}">Show the updated page</a></p></form>')

    @staticmethod
    def text(ident: str, field: str, label: str, longest: int = 500) -> str:
        return (f'<label for="{ident}">{esc(label)}</label><textarea id="{ident}" name="{field}" rows="2" minlength="5" '
                f'maxlength="{longest}" required></textarea>')

    @staticmethod
    def hidden(**kw: Any) -> str:
        return "".join(f'<input type="hidden" name="{k}" value="{esc(v)}">' for k, v in kw.items())

    @staticmethod
    def gate_table(v: dict[str, Any]) -> str:
        rows = "".join(
            f'<tr><th scope="row">{CHECKS[c["key"]]}</th><td data-label="Holds"><strong class="{"good" if c["ok"] else "bad"}">'
            f'{"Yes" if c["ok"] and not c["exception"] else "By exception" if c["ok"] else "No"}</strong></td>'
            f'<td data-label="Why">{esc(c["text"])}{" Exception " + c["exception"] + "." if c["exception"] else ""}</td></tr>'
            for c in v["checks"])
        return table(f"Checks for version {v['body']['version']}", [("Check", False), ("Holds", False), ("Why", False)], rows)

    # Release ------------------------------------------------------------------------------------------------------

    def home(self, g: Any, views: list[dict[str, Any]], who: Identity | None = None) -> str:
        parts = ""
        for v in views:
            i, b = v["case_id"], v["body"]
            parts += (f'<h2>Version {esc(b["version"])}: {esc(STATES[v["state"]].lower())}</h2><p>{esc(b["change"])}. '
                      f'<a href="{self.url("case/" + i)}">See the whole case</a></p>{self.gate_table(v)}')
        if not views:
            parts = "<p>No version is submitted yet.</p>"
        rights = "".join(f'<tr><th scope="row">{RIGHTS[k]}</th><td>{esc(name(u))}</td></tr>' for k, u in g.decision_rights().items())
        sim = ('<p class="muted">The assurance verdicts are a stand-in until the assurance stage is built.</p>'
               if g.verdicts()["simulated_only"] else
               '<p class="muted">The assurance verdicts come from Stage 29. Its author also wrote this stage.</p>')
        body = f"""<h1>The test passed. Can the bank release it?</h1>
<p class="lead">Not on the test alone. A version also needs a current right to use its data, an approval by somebody who did not build it, no serious open finding, and an assurance verdict that allows exactly this version.</p>
{sim}{parts}
<h2>Who decides</h2>{table("Decision rights", [("Right", False), ("Who (simulated)", False)], rights, stack=False)}"""
        return self.page("Release", body, current="home", who=who)

    def queue(self, g: Any, views: list[dict[str, Any]], who: Identity | None = None) -> str:
        rows = "".join(f'<tr><th scope="row"><a href="{self.url("case/" + v["case_id"])}">Version {esc(v["body"]["version"])}</a></th>'
                       f'<td data-label="State">{esc(STATES[v["state"]])}</td><td data-label="Still open">'
                       f'{esc(", ".join(CHECKS[k] for k in v["open"]) or "Nothing")}</td></tr>' for v in views)
        found = "".join(f'<tr><th scope="row">{f["finding_id"]}</th><td data-label="What">{esc(f["text"])}</td><td data-label="Weight">'
                        f'{esc(f["severity"])}</td><td data-label="State">{"Resolved" if f["resolved_by"] else "Open"}</td></tr>'
                        for f in g.findings())
        tools, forms = "", ""
        for t in g.store.cases("tool"):
            state = g.store.state(t["case_id"])
            tools += (f'<tr><th scope="row">{esc(t["body"]["name"])}</th><td data-label="Used for">{esc(t["body"]["used_for"])}</td>'
                      f'<td data-label="State">{esc(STATES[state])}</td></tr>')
            if who and who.role in ("audit_lead", "model_risk_officer"):
                for step in STEPS.get(state, ()):
                    ident = f"n-{t['case_id']}-{step}"
                    forms += self.form(f"tools/{t['case_id']}/step", f"{t['body']['name']}: {STATES[step].lower()}", "", "Save", "queue",
                                       self.hidden(step=step) + self.text(ident, "note", "Note (kept on record)"))
        if who:
            forms += self.form("tools/unapproved", "Report a tool that nobody approved", "Reporting your own use is fine.", "Report it", "queue",
                               '<label for="tool">Name</label><input id="tool" name="name" minlength="5" maxlength="80" required>'
                               + self.text("used", "used_for", "What is it used for?"), quiet=True)
        body = (f'<h1>What is waiting</h1>{table("Versions", [("Version", False), ("State", False), ("Still open", False)], rows)}'
                f'<h2>Findings</h2>{table("Findings", [("Finding", False), ("What", False), ("Weight", False), ("State", False)], found)}'
                f'<h2>Tools that nobody approved</h2><p>Report, limit, investigate, tell staff, then remove it or take it in properly.</p>'
                f'{table("Tools", [("Tool", False), ("Used for", False), ("State", False)], tools)}{forms}')
        return self.page("Queue", body, current="queue", who=who)

    def intake(self, who: Identity | None = None) -> str:
        if who and who.role != "engineering_lead":
            form = '<p class="verdict">Only the engineering lead submits a version. You can switch person at the top.</p>'
        else:
            form = self.form("submissions", "Submit a version", "It uses the same data and host as version 1.1.0.", "Submit", "queue",
                             '<label for="version">Version</label><input id="version" name="version" maxlength="20" required>'
                             + self.text("change", "change", "What changes?")
                             + '<label for="model">Model</label><input id="model" name="model" maxlength="80" required>'
                             '<label for="tier">Risk tier</label><select id="tier" name="tier"><option value="moderate">Moderate, 95% needed</option>'
                             '<option value="elevated" selected>Elevated, 98% needed</option><option value="high">High, 99% needed</option></select>'
                             '<p><input id="person" type="checkbox" name="human_review"> <label for="person">A person decides every dispute</label></p>'
                             '<p><input id="plan" type="checkbox" name="monitoring_plan"> <label for="plan">The monitoring plan is approved</label></p>')
        return self.page("New version", f'<h1>Submit a new version</h1><p class="lead">A version never changes after this. A change to the build is a new version '
                         f'with its own test, review and verdict.</p>{form}', current="intake", who=who)

    # One version --------------------------------------------------------------------------------------------------

    def case(self, v: dict[str, Any], who: Identity | None = None) -> str:
        i, b, forms = v["case_id"], v["body"], ""
        here, role = f"case/{i}", who.role if who else ""
        checks = {c["key"]: c for c in v["checks"]}
        live = v["state"] in ("released", "paused")
        if role in ("engineering_lead", "audit_lead") and not checks["data_rights"]["ok"]:
            forms += self.form(f"assets/{NOTES}/rights", "Record the right to use the dispute notes", "Name the permission, who gave it and when "
                               "it ends. Whoever records it cannot approve the version.", "Record it", here,
                               self.hidden(status="current", until="2027-06-30T00:00:00Z")
                               + self.text("basis", "basis", "Written permission (ends 2027-06-30)"), plain=True)
        if role == "engineering_lead":
            forms += self.form(f"submissions/{i}/test", "Record a test", "The counts come from outside. No model runs here.", "Record", here,
                               '<label for="cases">Cases</label><input id="cases" name="cases" type="number" min="1" data-scale="1" required>'
                               '<label for="passed">Passed</label><input id="passed" name="passed" type="number" min="0" data-scale="1" required>',
                               quiet=True)
        if role in ("engineering_lead", "release_manager", "model_risk_officer") and v["state"] in ("submitted", "blocked", "ready"):
            forms += self.form(f"submissions/{i}/validate", "Check it", "Runs every check except the approval.", "Check now", here)
        if role == "model_risk_officer" and v["state"] in ("blocked", "ready", "approved", "released", "paused") and v["standing"] != "valid":
            if who and who.user_id in v["involved"]:
                forms += '<p class="verdict">You took part in this version, so somebody else must review it.</p>'
            else:
                forms += self.form(f"submissions/{i}/review", f"Approve version {b['version']}", "Your approval covers exactly this version, these "
                                   "data rights and this policy. It ends after 90 days.", "Approve", here,
                                   self.hidden(outcome="approved") + self.text("yes", "reason", "What did you check?"))
                if not live:
                    forms += self.form(f"submissions/{i}/review", f"Refuse version {b['version']}", "The submitter gets your reason.", "Refuse", here,
                                       self.hidden(outcome="refused") + self.text("no", "reason", "Why?"), quiet=True)
        if role == "release_manager" and v["state"] in ("approved", "paused"):
            word = "release" if v["state"] == "approved" else "resume"
            forms += self.form(f"submissions/{i}/{word}", "Release it" if word == "release" else "Let it run again",
                               "Every check runs again at this moment.", "Release" if word == "release" else "Resume", here)
        if role and live:
            forms += self.form("incidents", "Report an incident", "A critical incident stops the version at once.", "Report", here,
                               self.hidden(case_id=i, source="monitoring") + '<label for="weight">Weight</label><select id="weight" name="severity">'
                               '<option value="critical">Critical</option><option value="serious">Serious</option><option value="minor">Minor</option></select>'
                               + self.text("what", "text", "What happened?"), quiet=True)
        for f in v["findings"]:
            if not f["resolved_by"] and role in ("engineering_lead", "release_manager"):
                forms += self.form(f"findings/{f['finding_id']}/resolve", f"Resolve {f['finding_id']}", esc(f["text"]), "Resolve", here,
                                   self.text(f"c-{f['finding_id']}", "cause", "What caused it?") + self.text(f"f-{f['finding_id']}", "fix", "What was fixed?"),
                                   plain=True)
        for x in v["incidents"]:
            if not x["closed_by"] and role == "model_risk_officer":
                forms += self.form(f"incidents/{x['incident_id']}/close", f"Close {x['incident_id']}", "Needs a resolved finding and a test that passed "
                                   "after the fix.", "Close", here, self.text(f"n-{x['incident_id']}", "note", "What did you check?"))
        log = "".join(f'<tr><th scope="row">{esc(EVENTS[e["type"]])}</th><td data-label="Who">{esc(name(e["actor"]))}</td><td data-label="Version">'
                      f'{esc(b["version"])}</td><td data-label="Then">{esc(STATES[e["state"]])}</td><td data-label="Note">{esc(said(e))}</td>'
                      f'<td data-label="When">{when(e["ts"])}</td></tr>' for e in v["events"])
        body = f"""<p><a href="{self.url('queue')}">All versions</a></p><h1>Payment assistant {esc(b['version'])}</h1>
<p class="lead"><span data-state-text>{esc(STATES[v['state']])}</span></p><p>{esc(b['change'])}. Risk tier: {esc(b['tier'])}. Build <code>{v['body']['artifact_hash'][:12]}</code>.</p>
{self.gate_table(v)}{forms}
<h2>History</h2>{table("History", [("Step", False), ("Who", False), ("Version", False), ("Then", False), ("Note", False), ("When", False)], log)}"""
        return self.page(f"Version {b['version']}", body, current="queue", who=who)

    # Inventory, register, retirement --------------------------------------------------------------------------------

    def inventory(self, g: Any, who: Identity | None = None) -> str:
        inv, now, rows, data = g.inventory, g.store.now(), "", ""
        names = {a["asset_id"]: a["name"] for a in inv.all()}
        for a in inv.all():
            rows += (f'<tr><th scope="row">{esc(a["name"])}</th><td data-label="Kind">{esc(a["kind"])}</td><td data-label="Owner">{esc(a["owner"])}</td>'
                     f'<td data-label="Risk">{esc(a["tier"])}</td><td data-label="Where">{esc(", ".join(a["geography"]))}</td><td data-label="Status">'
                     f'{esc(words(a["status"]))}</td></tr>')
            if c := a.get("contract"):
                r = inv.right(a["asset_id"])
                data += (f'<h3>{esc(a["name"])}</h3><p><strong>{"Right to use is current" if inv.right_is_current(a["asset_id"], now) else "No current right to use"}.'
                         f'</strong> {esc(r["basis"] if r else "Nothing is recorded")}.</p><ul><li>Record of truth: {esc(c["record_of_truth"])}</li>'
                         f'<li>Comes from: {esc(", ".join(names[x] for x in a["comes_from"]) or "its own source")}</li>'
                         f'<li>Allowed use: {esc(c["permitted_use"])}. Licence: {esc(c["licence"])}</li><li>Kept for {c["retention_days"]:,} days. '
                         f'Deletion: {esc(c["deletion"])}</li><li>Personal data: {"yes" if c["personal_data"] else "no"}</li></ul>')
        log = "".join(f'<tr><th scope="row">{esc(x["body"]["name"])}</th><td data-label="Change">{esc(x["reason"])}</td><td data-label="Who">'
                      f'{esc(name(x["actor"]))}</td><td data-label="When">{when(x["ts"])}</td></tr>' for x in reversed(inv.changes())
                      if x["reason"] != "First inventory")
        body = (f'<h1>What we run, and who owns it</h1>{table("Inventory", [("Name", False), ("Kind", False), ("Owner", False), ("Risk", False), ("Where", False), ("Status", False)], rows)}'
                f'<h2>Data</h2><p>For one purpose: {esc(config()["purpose"])}.</p>{data}<h2>Changes</h2>'
                + (table("Changes", [("Name", False), ("Change", False), ("Who", False), ("When", False)], log) if log else "<p>No change yet.</p>"))
        return self.page("Inventory", body, current="inventory", who=who)

    def applicability(self, rows: list[dict[str, Any]], who: Identity | None = None) -> str:
        shown = {"unverified": "Not verified"}  # the public scan keeps the other word for figures
        cells = "".join(
            f'<tr><th scope="row"><span>{esc(r["source"])}<br><span class="label">{esc(r["jurisdiction"])}. {esc(r["kind"])}</span></span></th>'
            f'<td data-label="Result"><strong>{esc(shown.get(r["status"], r["status"].capitalize()))}</strong></td>'
            f'<td data-label="What we found"><span>{esc(r["version"] + ". " if r["maps_to"] else "")}{esc(r["note"])}'
            + (f' <a href="{esc(r["source_url"])}">Official source</a>, read on {esc(r["checked_on"])}.' if r["maps_to"] else "")
            + f'</span></td><td data-label="Our steps">{esc(r["maps_to"] or "None mapped")}</td></tr>' for r in rows)
        mapped = sum(bool(r["maps_to"]) for r in rows)
        body = (f'<h1>Which outside rules might apply?</h1><p class="lead">{mapped} of {len(rows)} were read at their official source. '
                'The others are not mapped to anything.</p><p>An AI assistant read them. No lawyer and no independent person has checked the '
                'reading. A row goes back to pending when its next review is due.</p>'
                f'{table("Outside rules", [("Source", False), ("Result", False), ("What we found", False), ("Our steps", False)], cells)}'
                f'<p>{DISCLAIMER}</p>')
        return self.page("Outside rules", body, current="applicability", who=who)

    def retire(self, g: Any, who: Identity | None = None) -> str:
        inv, bot = g.inventory, "AST-220006"
        a = next((x for x in inv.all() if x["asset_id"] == bot), None)
        if a is None:
            return self.page("Retirement", "<h1>Retirement</h1><p>There is no inventory yet.</p>", current="retire", who=who)
        if a["status"] == "retired":
            r = inv.archived(bot)
            inner = (f'<p class="lead">Retired. The archive was read back: {r["records"]} records, hash <code>{r["sha256"][:12]}</code>.</p>'
                     f'<p><strong>Next duty:</strong> {esc(r["next_step"])}, by {r["due"][:10]}.</p>')
        else:
            items = "".join(f'<li><strong class="{"good" if c["ok"] else "bad"}">{"Done" if c["ok"] else "Open"}:</strong> {esc(c["text"])}</li>'
                            for c in inv.retirement_checks(bot))
            inner = f'<p class="lead">Still running.</p><ul>{items}</ul>'
            if who and who.role == "release_manager":
                inner += self.form(f"assets/{bot}/retire", "Retire it", "The archive is stored and read back first.", "Retire", "retire",
                                   '<p><input id="gone" type="checkbox" name="access_revoked"> <label for="gone">All access is revoked</label></p>')
        return self.page("Retirement", f'<h1>{esc(a["name"])}</h1>{inner}', current="retire", who=who)

    def error(self, code: int, message: str, who: Identity | None = None, path: str = "") -> str:
        title = {403: "You cannot open this", 404: "We could not find that"}.get(code, "That did not work")
        return self.page(title, f'<h1>{title}</h1><p>{esc(message)}</p><p>Switch who you are viewing as at the top.</p>', who=who)


def said(e: dict[str, Any]) -> str:
    p = e["payload"]
    if e["type"] in ("validated", "release_refused"):
        return "Open: " + ", ".join(CHECKS[k] for k in p["open"]) if p["open"] else "Every check holds"
    if e["type"] == "exception_granted":
        return f"{CHECKS[p['item']]}, until {p['ends_at'][:10]}"
    return p.get("reason") or p.get("text") or p.get("fix") or p.get("note") or ""
