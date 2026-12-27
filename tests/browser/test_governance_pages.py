from __future__ import annotations

import os
from pathlib import Path

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.browser
AXE = Path(os.environ.get("AXE_PATH", Path(__file__).parents[2] / "node_modules/axe-core/axe.min.js"))
ENG, RISK, OPS, AUDIT = "u-group-eng", "u-group-risk", "u-group-ops", "u-group-audit"
CASE = "/governance/case/CASE-220001"
PAGES = [("/governance", "u-group-comm"), ("/governance/queue", AUDIT), ("/governance/intake", ENG),
         ("/governance/intake", RISK), ("/governance/inventory", OPS), ("/governance/applicability", AUDIT),
         ("/governance/retire", OPS), (CASE, OPS), ("/governance/case/CASE-220002", RISK)]


def press(page, form, nth=0):
    at = page.locator(f"form[data-api$='{form}']").nth(nth)
    at.locator("[role=status]").evaluate("e => { e.textContent = '' }")  # or a second press reads the first answer
    at.locator("button[type=submit]").click()
    expect(at.locator("[role=status]")).not_to_be_empty()
    return at.locator("[role=status]").inner_text()


def test_from_a_good_test_to_a_paused_version(governance_day, open_page):
    """The path the demo follows: blocked, the right, no self-approval, approval, release, incident."""
    page = open_page("/governance/intake", ENG)
    page.fill("#version", "1.1.0")
    page.fill("#change", "Adds a model that suggests the dispute reason")
    page.fill("#model", "reason-model-a (simulated)")
    page.check("#person")
    page.check("#plan")
    assert press(page, "/submissions") == "Saved."
    page = open_page(CASE, ENG)
    page.fill("#cases", "100")
    page.fill("#passed", "98")
    assert press(page, "/test") == "Saved."
    page = open_page(CASE, ENG)
    assert "98 of 100" in page.inner_text("main") and press(page, "/validate") == "Saved."
    page = open_page(CASE, ENG)
    assert page.inner_text("[data-state-text]") == "Blocked" and "No current right to use" in page.inner_text("main")
    page.fill("#basis", "The privacy lead confirmed it in writing")
    assert press(page, "/rights") == "Saved."
    page = open_page(CASE, ENG)
    assert page.locator("form[data-api$=review]").count() == 0
    page = open_page(CASE, RISK)
    page.fill("#yes", "The right, the test and the verdict are on record")
    assert press(page, "/review") == "Saved."
    page = open_page(CASE, OPS)
    assert press(page, "/release") == "Saved."
    page = open_page(CASE, OPS)
    page.fill("#what", "Three customers got the wrong letter")
    assert press(page, "/incidents") == "Saved."
    page = open_page(CASE, OPS)
    assert page.inner_text("[data-state-text]") == "Paused" and "FND-220001" in page.inner_text("main")


def test_closing_too_early_is_refused_on_the_page(governance_day, open_page):
    from meridian.stages.s22_pipeline import approve, people
    g = governance_day[1].governance
    i = approve(g)
    g.release(people()["operator"], i, "b:1")
    g.open_incident(people()["operator"], "b:2", i, "critical", "monitoring", "Three wrong letters")
    page = open_page(CASE, RISK, expect_errors=True)
    page.locator("form[data-api$='/close'] textarea").fill("It looks fine again")
    assert "still open" in press(page, "/close")


def test_review_with_the_keyboard_only(governance_day, open_page):
    from meridian.stages.s22_pipeline import people, restore_rights, submit
    g = governance_day[1].governance
    i = submit(g, "1.1.0")
    restore_rights(g)
    g.validate(people()["engineer"], i, "b:1")
    page = open_page("/governance/queue", RISK)

    def tab_to(selector):
        for _ in range(60):
            page.keyboard.press("Tab")
            if page.evaluate("s => document.activeElement.matches(s)", selector):
                assert page.evaluate("getComputedStyle(document.activeElement).outlineStyle") != "none"
                return
        raise AssertionError(f"Tab never reached {selector}")
    tab_to(f"a[href$='{i}']")
    page.keyboard.press("Enter")
    page.wait_for_url(f"**{CASE}")
    tab_to("#yes")
    page.keyboard.type("The right, the test and the verdict are on record")
    tab_to("form[data-api$=review] button")
    page.keyboard.press("Enter")
    expect(page.locator("form[data-api$=review] [role=status]").first).to_have_text("Saved.")
    page.keyboard.press("Enter")
    expect(page.locator("[data-state-text]")).to_have_text("Approved, not released")


@pytest.mark.parametrize("width", [375, 1280])
def test_governance_pages_at_two_widths_without_errors(governance_site, open_page, width):
    for path, user in PAGES:
        page = open_page(path, user, width)
        assert page.evaluate("document.documentElement.scrollWidth") <= width, f"{path} scrolls sideways at {width}"
        assert page.locator("h1").count() == 1, path


@pytest.mark.parametrize("dark", [False, True])
def test_governance_pages_pass_axe(governance_site, open_page, dark):
    if not AXE.exists():
        pytest.skip("axe-core is not installed; set AXE_PATH")
    for path, user in PAGES:
        page = open_page(path, user, dark=dark)
        page.evaluate(AXE.read_text(encoding="utf-8"))
        found = page.evaluate("axe.run().then(r => r.violations.map(v => v.id + ': ' + v.nodes[0].html))")
        assert found == [], f"{path}: {found}"
