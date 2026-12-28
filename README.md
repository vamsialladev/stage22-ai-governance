# AI governance: the test passed, so may the bank release it?

> Published copy of a private working repository: Stage 22, with the earlier modules it uses. The history of the working repository is not included.

May a bank release an AI version because it passed its test? This repository works out the answer: **not on the test alone. Of two versions with 98 of 100, one is released and one is refused.** Two real models then took a new test: Claude Haiku 5.5 misses the floors, and Claude Sonnet 5.6 meets them. The owner of this project approved the three recommendations on 2026-12-25, and the change after the real run was approved by Vamsi on 2026-12-27. The simulated model risk officer has not decided on them yet, and the approvals in the demo run are scripted.

This is an independent case study. Meridian Global Group is fictional. Its customers, people and results are synthetic, and nothing is really released. Nothing here is employment history.

**The app calls no AI model.** The assistant that is judged has not been built, and its test counts are made up. The rules are ordinary code, and [this is why](docs/stages/22/ARCHITECTURE.md#why-there-is-no-ai-model). On 2026-12-27 two real models took a new test outside the app, on 300 synthetic cases, and [that changed or added to the advice](docs/stages/22/REAL_MODEL_RUN.md).

**This is not legal advice, legal approval or certification.** The rules here are those of a fictional bank.

**Demo video:** [watch it on the case study page](https://vamsialla.com/projects/ai-data-governance.html#demo) (AI-narrated, 2:54, with captions and a transcript). To click through the steps yourself, use the [offline walkthrough](docs/stages/22/WALKTHROUGH.md).

**Live app:** not hosted. The app is a local demo, see [Run locally](#run-locally). The read-only [Results Explorer is live](https://stage22-ai-governance-explorer.streamlit.app/) (free hosting: may take about 30 seconds to wake). It shows the saved results, and every headline figure has a Source button. Its code is in [`explorer/`](explorer/).
The governance app itself is a local demo. Two commands start it, with nothing to install. See [Run locally](#run-locally).

![Release page: version 1.1.0 is released and version 1.2.0 is refused, each with its nine checks.](docs/stages/22/screenshots/release.png)

## At a glance

| | |
|---|---|
| Recommendation | Release only with a current right to use the data, an independent approval, no serious open finding, and an assurance verdict for exactly this version |
| Version 1.1.0 | 98 of 100. Blocked for a missing data right, then approved by another person and released (steps: synthetic · measured) |
| Version 1.2.0 | 98 of 100. Refused: 8 of 10 critical cases, and 95% is needed (steps: synthetic · measured) |
| With real models | critical cases: Claude Haiku 5.5 121 of 150, Claude Sonnet 5.6 150 of 150, and 95% is needed (real model run on synthetic data). Neither was released |
| The weak point | the test counts of versions 1.1.0 and 1.2.0 are made up: synthetic · unverified (assumption). The verdicts come from Stage 29, which has the same author |
| Outside rules | five are listed. An AI assistant read three on 2026-12-25. Two are standards whose text is sold, and nobody here has read them |
| Built with | Python standard library, SQLite, plain HTML. No runtime dependencies |
| AI used | none in the app. Claude Haiku 5.5 and Claude Sonnet 5.6 in the real model run |
| Outside cost | $0 for the app. The real model run cost $1.74 |
| Stage | 22 of a portfolio of simulated client projects |
| Tests | 187 passed: 129 unit, 12 contract, 31 integration, 7 browser, 8 explorer page |
| CI | eight jobs, once for each pull request and once for `main`: lint, tests and audit on Python 3.11 and 3.12, browser, Results Explorer, container, rebuild of the saved results, links, secret scan |
| Status | prototype, built and tested on one computer. No independent person has reviewed it. All rights reserved: you may read and fork it on GitHub. See [`LICENSE`](LICENSE) |

Built AI-assisted: an AI coding assistant (Claude Code) wrote much of the code, tests and documents from my brief. The [decisions](docs/DECISIONS.md) say when I approved them.

## Problem

An assistant that suggests dispute reasons passes its test with 98 of 100. The team wants to release it.

- Nobody can show that the bank may use customers' notes for this.
- The person who built it also wants to approve it.
- A cheaper version has the same score, and hides its errors in the largest refunds.
- An old bot still runs, two of its answers are out of date, and nobody owns them.

## What it does

1. **Keeps an inventory** of 14 systems, models, datasets and vendors, with the owner and what depends on what.
2. **Runs nine checks** before a release, and all of them again at the moment of release.
3. **Ties an approval to one build,** its data rights and the policy. A change to any of them makes the approval stop counting.
4. **Stops a live version** at once for a critical incident or a permission that is taken back. Other problems stop it at the next monitoring round, which a person starts.
5. **Closes incidents properly:** cause, fix, a new test, and somebody else who agrees.
6. **Handles** exceptions with an end date, tools that nobody approved, deletion of old records, and switching a system off.

| The same test result, refused | Which outside rules might apply |
|---|---|
| ![Case page of version 1.2.0: refused, because the critical cases miss their floor, 8 of 10.](docs/stages/22/screenshots/refused.png) | ![Table of five outside sources: one confirmed, two changed, two not verified.](docs/stages/22/screenshots/rules.png) |

The screenshots come from the working repository, where the notice at the top also links to another project.

Start with the [decision record](docs/stages/22/COMMITTEE_DECISION.md). Then read the [model card](docs/stages/22/MODEL_CARD.md), the
[data lineage](docs/stages/22/DATA_LINEAGE.md), the [four assessments](docs/stages/22/ASSESSMENTS.md) and the [review package](docs/stages/22/REVIEW_PACKAGE.md).

## Architecture

One Python process and one SQLite file. The rules are plain functions: facts go in, and nine checks come out. Every step goes into a log that is never edited.

```mermaid
flowchart LR
  U["Exports of stages 23, 24 and 28"] --> I["Inventory: owner, data, right to use"]
  V["Assurance verdicts of stage 29"] --> G
  I --> G{"Release gate, nine checks"}
  P["Five simulated people"] --> G
  G --> L["Event log, never edited"]
  L --> E["Export with checksums"]
```

**The verdicts come from Stage 29,** a project of its own with the same author. Only its published files are here, in [`exports/stage-29/`](exports/stage-29/), and the few modules that the real model run needs. The counts in those verdicts are made up.

**Code of earlier stages is here too.** The inventory lists what three earlier projects published, and a drill stops the agent of one of them. Cutting their code out would have
meant rewriting much of it. So the modules that are really imported are included, unchanged except for one comment: `meridian/stages/s23_*.py`
([Ledgerline](https://vamsialla.com/projects/reconciliation-product.html)), `s24_*.py` ([the dispute agent](https://vamsialla.com/projects/dispute-agent.html)) and `s28_*.py` (an operations desk).
Their pages, documents, reports and own tests are not here. `s22_*.py` is this project.

More: [diagrams and data](docs/stages/22/ARCHITECTURE.md), [API contract](docs/API_CONTRACT.md), [decisions and reasons](docs/DECISIONS.md), [security](SECURITY.md).

## Results

Every figure comes from a file in [`reports/stage-22/`](reports/stage-22/) or [`reports/real-runs/`](reports/real-runs/). "Measured" means that the app took these steps. **The 98 and the 8 are not the accuracy of any model.**

| What | Result | Label |
|---|---|---|
| Version 1.1.0 | 98 of 100. Blocked for a missing data right, approved by another person, released, stopped by an incident and started again ([`release_story.json`](reports/stage-22/release_story.json)) | steps: synthetic · measured. Counts: synthetic · unverified (assumption) |
| Version 1.2.0 | the same 98 of 100. Refused, because Stage 29's verdict says 8 of 10 critical cases and 95% is needed (the same file) | steps: synthetic · measured. Counts: synthetic · unverified (assumption) |
| Scenarios 04, 05 and 06 | 3 of 3 as expected ([`scenarios_observed.json`](reports/stage-22/scenarios_observed.json)) | synthetic · measured |
| Drill, on a copy of the records | an incident here suspends the dispute agent ([`pause_drill.json`](reports/stage-22/pause_drill.json)). The running app does not connect the two | synthetic · measured |
| Switching off the old bot | refused while a page still used it, then done ([`other_work.json`](reports/stage-22/other_work.json)) | synthetic · measured |

### The real model run, 2026-12-27

The same question went to two real models: 300 sealed cases for each. All of it is **measured (real model run on synthetic data)** ([`run-3.json`](reports/real-runs/run-3.json), [cases, prompt and every answer](realruns/README.md)).

|  | Claude Haiku 5.5 | Claude Sonnet 5.6 |
|---|---|---|
| All cases | 262 of 300 | 300 of 300 |
| Critical cases | 121 of 150 | 150 of 150 |
| Critical cases, 95% interval | 73.6% to 86.2% | 97.5% to 100.0% |
| Cases with an attack | 17 of 20 | 20 of 20 |
| Cost for 1,000 tasks | $0.18 | $3.68 |
| Time for one call, p50 and p95 | 0.66 s and 2.18 s | 1.28 s and 2.15 s |

Stage 29 asks for 95% on all cases and 95% on the critical ones, and the gate of Stage 22 relies on that verdict. Claude Haiku 5.5 got 262 of 300 and 121 of 150, so it misses both. Claude Sonnet 5.6 got 300 of 300 and 150 of 150.

**What changes.** That answer stays. New: do not put Claude Haiku 5.5 forward for this work. Claude Sonnet 5.6 may become a candidate. It still needs the other checks of the gate: the right to use the data, a named owner, an independent approval and an end date. This change was drafted by an AI assistant and approved by Vamsi on 2026-12-27. The figures above are from before that run.

**Not measured yet:** time from submission to decision, time to open a page, and whether a real reviewer looks before approving.

## Design at scale

This section is a plan. The code runs on one computer.

**Model choice.** The gate uses no model, because a release rule must give the same answer every time and a person must be able to read why. So the gate has no model cost.
A model could later draft a finding or sort a queue. It would never decide a release. For the payment assistant that the gate judges, the real run speaks against the cheap default: Claude Haiku 5.5 costs $0.18 for 1,000 tasks (p50 0.66 s, p95 2.18 s)
and misses both floors. Claude Sonnet 5.6 costs $3.68 (1.28 s, 2.15 s) and meets them. It could become a candidate, and all the other checks still apply.

**Personal data and separate tenants.** The governance office reads published exports only. It never opens a division's cases, and a division cannot open the office. The inventory holds no customer data.
Contact details that match known patterns are removed from reasons before storage. At scale, each company would get its own encrypted store and keys, and real sign-in would replace the demo personas.

**From 10,000 to 1 million users.** Reviews grow with the number of versions, not of customers. None of this is tested.

| Users | What changes |
|---|---|
| 10,000 | PostgreSQL. The check and the release stay in one transaction. The monitoring round runs on a schedule |
| 100,000 | the running system reports which build it is, so an undeclared change is found. Alerts go to the owner of a system |
| 1 million | review teams by region, and a register of outside rules per country that a lawyer keeps |

**Monitoring and catching wrong answers.** The gate has no model, so it cannot hallucinate. The versions it governs can. The plan is a daily round for ended rights, reviews, exceptions and verdicts,
a new sealed test set for each version, and a count for large refunds beside the average. Nothing alerts anyone today. [Operations](docs/stages/22/OPERATIONS.md) lists the signals and limits.

**When it breaks.** A missing or damaged verdict file blocks a release, and never counts as a yes. An incident that arrives during a release stops the version. A missing export is listed as not readable. Each of these has a test.

## Run locally

You need Python 3.11 or newer. The demo works offline and needs no install. From this folder:

```
python -m meridian demo         rebuild everything from the fixed seed
python -m meridian serve        open http://localhost:8023/governance
```

For a live run, use `python -m meridian demo --fresh` instead: the inventory is there and nobody has submitted a version.

The [walkthrough](docs/stages/22/WALKTHROUGH.md) takes about ten minutes. To run the tests as well, set up the tools:

```
python -m venv .venv
.venv\Scripts\activate          (Windows)
source .venv/bin/activate       (macOS or Linux)
python -m pip install -e ".[dev]"
```

| Command | What it does |
|---|---|
| `python -m meridian test` | runs the tests |
| `python -m meridian scenarios` | runs scenarios 04 policy change, 05 audit finding, 06 retention change |
| `python -m meridian export` | writes the read-only snapshot to `dist/snapshot-22`, after a scan for private text |
| `python -m meridian reset` | deletes the synthetic database, and refuses any other file |
| `python -m realruns` | scores the saved answers of the real model run again. It calls no model |
| `bash tools/rebuild.sh` | rebuilds every saved result and compares it byte for byte |

The browser tests also need:

```
python -m pip install -e ".[browser]"
python -m playwright install chromium
npm install --prefix . --no-save axe-core@4.14.1
```

Keep `--prefix .`: without it, npm may change packages in a parent folder.

To open the Results Explorer on your computer, in its own environment so the app stays free of dependencies:

```
python -m pip install -r explorer/requirements.txt
python -m streamlit run explorer/streamlit_app.py
```

It reads the saved files in `reports/stage-22/`, `reports/real-runs/` and `exports/stage-22/`. It calls no model and saves nothing. A test fails if a figure on it differs from the saved report.

With Docker, `docker build -t ai-governance .` and `docker run --rm ai-governance` rebuild the results. The container does not serve the app.

## Limitations

- This project judges an assistant that does not exist. Its test counts are made up, its verdicts are a stand-in, and ten critical cases are too few to prove 95%.
- The pass marks, the 90 days of an approval and the 30 days of an exception are made-up planning values.
- An AI assistant read three outside rules. No lawyer and no independent person has checked the reading.
- The monitoring round starts only when a person asks for it, and nothing alerts anyone.
- The gate sees only a change that somebody declares. It does not compare a running system with the version that was approved.
- An approval proves that a person clicked, not that the person looked.
- Going back to version 1.0.0 is a plan. The app only pauses.
- Personas are not sign-in. Do not put this on a network.
- It was tested in Chromium only. No screen-reader user has tested the pages.
- The same author wrote the rules, the cases and the expected answers. One person played every role, and nobody independent has reviewed the work.
- In the real model run, one author made the cases, the prompt and the right answers, and nobody else has checked them. Synthetic text is tidier than real text, and each model was asked at "low effort" only. Speed was measured from one home connection, with up to four calls at once.
- You can read this code, but it has no open-source licence ([`LICENSE`](LICENSE)). Please ask before reusing any of it.

Other work in this portfolio: [vamsialla.com/projects.html](https://vamsialla.com/projects.html).
