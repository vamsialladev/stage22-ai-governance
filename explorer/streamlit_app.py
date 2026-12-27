"""AI Governance Results Explorer: the saved results of Stage 22, read-only.

It reads committed files in `reports/stage-22/` and `exports/stage-22/`, the same ones the read-only snapshot is built
from. It calls no AI model, needs no key, runs no test and saves nothing. Run it:

    python -m pip install -r explorer/requirements.txt
    python -m streamlit run explorer/streamlit_app.py

Fictional company, synthetic data.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from explorer import figures as fx  # noqa: E402
from explorer.parts import decision, evidence_tab, footer, headline, md, rows, table, when, words  # noqa: E402
from explorer.real import pointer, real_tab  # noqa: E402


def pick(key: str) -> dict:
    return next(d for d in fx.records("decisions") if d["decision_id"] == key)


def answer_tab(figures: list[fx.Figure]) -> None:
    st.warning(
        "**Not on the test alone.** Two versions reach the same 98 of 100. One is released after its data right is on "
        "record and somebody else has approved it. The cheaper one is refused, because it fails on the large refunds."
    )
    headline(figures, "answer")
    pointer()
    st.subheader("The three recommendations")
    for d in fx.records("decisions"):
        with st.expander(md(f"{d['question']} {d['recommendation']}")):
            decision(d)
    st.caption(
        "The assistant that is judged has not been built. Its test counts are made up. The assurance verdicts come "
        "from Stage 29, which has the same author. The people who disagree and decide here are simulated. "
        "Dates follow a simulated calendar, in 2027."
    )


def release_tab(figures: list[fx.Figure]) -> None:
    st.markdown(
        "Version 1.1.0 passed its test and was still blocked, because nobody could show the right to use the notes. "
        "Every step below was taken by the app in the saved run."
    )
    rows(figures, "release")
    story = fx.report("release_story")
    st.markdown(md(f"**Why it was blocked first**  \n{story['first']['blocked_why'][0]}"))
    st.markdown(md(f"**Why the cheaper one was refused**  \n{story['second']['approval_tried']}"))
    st.subheader("Where both versions stand")
    table(
        [
            {
                "Version": c["version"],
                "Change": c["change"],
                "State": words(r["state"]),
                "Verdict": r["verdict"],
                "Open checks": ", ".join(words(x) for x in r["open_checks"]) or "none",
                "As of (simulated)": when(r["as_of"]),
            }
            for c, r in zip(fx.records("release_candidates"), fx.records("review_status"), strict=True)
        ]
    )


def inventory_tab(figures: list[fx.Figure]) -> None:
    rows(figures, "inventory")
    assets = fx.records("inventory")
    names = {a["asset_id"]: a["name"] for a in assets}
    left, right = st.columns(2)
    kinds = left.multiselect("Kind", sorted({a["kind"] for a in assets}), format_func=str.capitalize, key="kinds")
    owners = right.multiselect("Owner", sorted({a["owner"] or "nobody" for a in assets}), key="owners")
    shown = [
        a for a in assets if (not kinds or a["kind"] in kinds) and (not owners or (a["owner"] or "nobody") in owners)
    ]
    st.caption(f"Showing {len(shown)} of {len(assets)} entries. The owners are roles, not people.")
    table(
        [
            {
                "ID": a["asset_id"],
                "Name": a["name"],
                "Kind": a["kind"].capitalize(),
                "Owner": a["owner"] or "nobody",
                "State": words(a["status"]),
                "Depends on": ", ".join(names.get(x, x) for x in a["depends_on"]),
            }
            for a in shown
        ]
    )


def rules_tab(figures: list[fx.Figure]) -> None:
    st.markdown(
        "Which outside rules might matter to a bank like this one? **This is not legal advice, legal approval or "
        "certification.** No lawyer has checked the reading."
    )
    rows(figures, "rules")
    listed = fx.report("applicability")["rows"]
    known = sorted({r["status"] for r in listed})
    states = st.multiselect("Result of the check", known, format_func=words, key="states")
    for r in (r for r in listed if not states or r["status"] in states):
        st.markdown(md(f"**{r['source']}** · {r['jurisdiction']} · {r['kind']} · {words(r['status'])}"))
        checked = f"Read on {r['checked_on']}. {r['version']}. " if r["checked_on"] else "Not read. "
        link = f" [Official page]({r['source_url']})" if r["source_url"] else ""
        st.caption(md(checked + r["note"]) + link)


def stress_tab(figures: list[fx.Figure]) -> None:
    rows(figures, "stress")
    for r in fx.report("scenarios_observed")["results"]:
        st.markdown(md(f"**Scenario {r['scenario']}, {r['name']}.** {r['customer_impact']} {r['recovery']}"))
    st.caption("Speed of the app: not measured yet. Whether a real reviewer looks before approving: not measured yet.")


def main() -> None:
    st.set_page_config(page_title="AI Governance Results Explorer", page_icon="🗂️", layout="wide")
    st.title("AI Governance Results Explorer")
    st.markdown(
        "The test passed, 98 of 100. May the bank release it? These are the **saved results** of a release gate with "
        "nine checks. Nothing runs here, and every headline figure has a **Source** button."
    )
    st.info(
        "**Fictional company, synthetic data. This page calls no AI model.** The test counts are made up. "
        "The governance app itself runs on one computer and is not hosted."
    )
    figures = fx.load()
    tabs = st.tabs([*fx.GROUPS.values(), "Evidence"])
    shows = (answer_tab, real_tab, release_tab, inventory_tab, rules_tab, stress_tab, evidence_tab)
    for tab, show in zip(tabs, shows, strict=True):
        with tab:
            show(figures)
    footer()


main()
