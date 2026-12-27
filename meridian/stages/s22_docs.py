"""The decision evidence of Stage 22, written from the saved results: `python -m meridian.stages.s22_docs`.

A test compares the files with the results, so a figure in them cannot go out of date unnoticed."""

from __future__ import annotations

import csv
import io
import json
from typing import Any

from meridian import paths
from meridian.stages import s22_inputs
from meridian.stages.s22_config import DISCLAIMER, check_claims, fixture
from meridian.stages.s28_docs import LATER, head, row

FOLDER = paths.ROOT / "docs" / "stages" / "22"
NOTE = (f"> Independent case study on a fictional company. All data is synthetic. People and approvals are simulated. "
        f"{DISCLAIMER}\n")
CARD = """
## What it would do

Version 1.1.0 suggests one of the fixed dispute reasons to an analyst, from the note in the case. A person decides every
dispute. It never sends money, and it never writes to a customer. **It has not been built. No model was run.**

## What it was tested on

"""
LINEAGE = """
```mermaid
flowchart LR
  c["Customer writes a note"] --> log["Dispute case log, the record of truth"]
  a["Analyst writes a note"] --> log
  log --> notes["Dispute notes, AST-220003"]
  bank["Bank and ledger feeds, Stage 23"] --> pay["Matched payments, AST-220004"]
  pay --> notes
  notes --> model["Dispute reason model, simulated, AST-220002"]
  model --> assistant["Payment dispute assistant, AST-220001"]
  pay --> assistant
  assistant --> person["Analyst decides"]
```

"""


def memo(ds: list[dict[str, Any]]) -> str:
    out = f"# Committee decision record\n\n{NOTE}\n{LATER}\n**Status: {ds[0]['approval_status']}**\n"
    for d in ds:
        out += f"\n## {d['decision_id']}: {d['question']}\n\n**{d['recommendation']}** {d['rationale']}\n\n"
        out += head("Option", "Decision", "Why")
        for a in d["alternatives"]:
            out += row(a["name"], "Chosen" if a["chosen"] else "Not chosen", a["reason"])
        out += (f"\n- **Disagreement (simulated):** {d['dissent']}\n- **For customers:** {d['customer_impact']}\n"
                f"- **We go back if:** {d['rollback_trigger']}\n"
                f"- **Who:** recommended by {d['recommender']}, to be decided by {d['approver']}, "
                f"run by {d['operator']}, appeals to {d['appeal_owner']}\n"
                f"- **Evidence:** {', '.join(d['evidence_ids'])}. Review on {d['review_date']}. "
                f"Ends {d['expiry'][:10]}\n")
    return out


def card(versions: list[dict[str, Any]], verdicts: list[dict[str, Any]], stand_in: bool) -> str:
    out = f"# Model card: payment dispute assistant\n\n{NOTE}{CARD}"
    out += head("Version", "Payment test", "Stage 29's sealed set, overall", "Critical cases", "Verdict")
    for v in versions:
        s, t = next(x for x in verdicts if x["version"] == v["version"]), v["test_runs"][0]
        out += row(v["version"], f"{t['passed']} of {t['cases']}",
                   f"{s['overall']['passed']} of {s['overall']['cases']}",
                   f"{s['critical']['passed']} of {s['critical']['cases']}", s["verdict"])
    return out + ("\nThese are two different test sets, so both figures of a version can be true. "
                  "**All counts are made up. They are not the accuracy of any model.** "
                  + ("The verdicts are a stand-in until Stage 29 is built (SIMULATED ONLY)." if stand_in else
                     "The verdicts come from Stage 29, which has the same author.")
                  + "\n\n## Limits\n\n- Ten critical cases are too few to prove 95%, even when all ten "
                  "pass.\n- Notes in other languages than English are not tested.\n- A note with two reasons goes to a "
                  "person.\n- Cost and speed: not measured yet.\n")


def lineage(assets: list[dict[str, Any]]) -> str:
    out = f"# Data lineage and contracts\n\n{NOTE}{LINEAGE}" + head(
        "Dataset", "Record of truth", "Allowed use", "Licence", "Kept for", "Deletion", "Right to use")
    for a in assets:
        if c := a["contract"]:
            r = a["right_to_use"]
            out += row(a["name"], c["record_of_truth"], c["permitted_use"], c["licence"],
                       f"{c['retention_days']:,} days", c["deletion"],
                       f"{r['status'].capitalize()} until {(r['until'] or 'no date')[:10]}. {r['basis']}")
    words = fixture("inventory")["glossary"]
    return out + "\n## Words\n\n" + "".join(f"- **{k.capitalize()}:** {v}.\n" for k, v in words.items())


def assessments() -> str:
    out = f"# Four short assessments\n\n{NOTE}\n" + head("Area", "Question", "Finding", "Owner", "Review on")
    for a in fixture("assessments")["assessments"]:
        out += row(a["area"], a["question"], a["finding"], a["owner"], a["review_date"])
    return out


def retirement(work: dict[str, Any]) -> str:
    r = work["retirement"]
    return (f"# Retirement record: legacy FAQ bot\n\n{NOTE}\n"
            f"1. The first try was refused: \"{work['retired_too_early']}\"\n"
            "2. The help page no longer links to the bot, and the finding is resolved.\n"
            "3. All access is revoked (simulated).\n"
            f"4. The archive holds {r['records']} answers. It was read back and matches its hash "
            f"`{r['sha256'][:16]}`.\n\n"
            f"**Next duty:** {r['next_step'].lower()}, by {r['due'][:10]}. Owner: Payments operations manager "
            "(simulated).\n")


def register(rows: list[dict[str, Any]]) -> str:
    keys = ("source", "jurisdiction", "kind", "version", "source_url", "checked_on", "check_type", "reviewer",
            "review_by", "maps_to", "note", "status")
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(keys)
    w.writerows([[r[k] or "" for k in keys] for r in rows])
    return out.getvalue()


def build() -> dict[str, str]:
    def load(folder: Any, name: str) -> Any:
        return json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
    exp, rep = paths.exports(22), paths.reports(22)
    v = s22_inputs.verdicts()
    out = {"COMMITTEE_DECISION.md": memo(load(exp, "decisions")["records"]),
           "MODEL_CARD.md": card(load(exp, "release_candidates")["records"], v["records"], v["simulated_only"]),
           "DATA_LINEAGE.md": lineage(load(exp, "inventory")["records"]), "ASSESSMENTS.md": assessments(),
           "RETIREMENT_RECORD.md": retirement(load(rep, "other_work")),
           "applicability.csv": register(load(rep, "applicability")["rows"])}
    for text in out.values():
        check_claims(text)
    return out


def main() -> None:
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name, text in build().items():
        (FOLDER / name).write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote docs/stages/22/{name}")


if __name__ == "__main__":
    main()
