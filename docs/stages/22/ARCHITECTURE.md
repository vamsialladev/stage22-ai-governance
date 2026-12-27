# Architecture

The bank is fictional and the data is synthetic. The assistant that is judged here has not been built, and its test counts are made up. These are illustrative internal
rules, not legal advice.

The rules are plain functions in `meridian/stages/s22_gate.py`: facts go in, nine checks come out. `s22_release.py` reads the facts and writes each step to a log
that is never edited. The decisions behind it are [D-67 to D-74](../../DECISIONS.md#stage-22-governance).

## Why there is no AI model

**Later, on 2026-12-27, two real models were asked this stage's question:** [what they did, and what changes](REAL_MODEL_RUN.md). The app still calls none.

A release rule must give the same answer every time, and a person must be able to repeat it by hand. So the gate compares whole numbers, dates and records. A model
could later help to draft a finding or to sort a queue. It would never decide a release. No hosted model is used here. Two were tested on 2026-12-27, beside the app ([result](REAL_MODEL_RUN.md)).

## Context

```mermaid
flowchart LR
  up["Exports of Stages 23, 24 and 28"] --> inv["Inventory: owner, data, right to use"]
  ver["Assurance verdicts<br/>of Stage 29"] --> gate
  subgraph app["Governance office, on this computer only"]
    inv --> gate{"Release gate<br/>nine checks"}
    gate --> log["Log, never edited"]
  end
  people["Five simulated people<br/>of the group office"] --> gate
  log --> out["Export with checksums<br/>read-only snapshot"]
```

## From a good test to a release

```mermaid
sequenceDiagram
  participant E as Engineering lead
  participant S as Server
  participant R as Model risk officer
  participant O as Operations manager
  E->>S: submit version 1.1.0 and its test, 98 of 100
  E->>S: check it
  S-->>E: blocked: no current right to use the notes
  E->>S: record the written permission
  E->>S: approve it
  S-->>E: refused, you took part
  R->>S: approve
  S->>S: keep a hash of the build, rights, data contracts and policy
  O->>S: release
  S->>S: run all nine checks again, under the write lock
  S-->>O: released (simulated)
  O->>S: critical incident
  S->>S: paused in the same step
```

## The nine checks

| Check | Holds when | If it fails while live |
|---|---|---|
| Test | the latest test reaches the mark of its risk tier: 95%, 98% or 99% | is shown, and the version goes on |
| Data rights | every dataset has a current written permission | **stops the version** |
| A person decides | the submission says so | **stops the version** |
| Assurance verdict | a verdict for exactly this build says "allowed" and has not ended | **stops the version** |
| Findings and incidents | nothing serious or critical is open | **stops the version** |
| Release policy | its review date lies ahead | is shown, and the version goes on |
| Monitoring plan | it is approved. Exceptions of up to 30 days in total are possible | is shown, and the version goes on |
| Review of the host | it has not ended. Exceptions of up to 30 days in total are possible | is shown, and the version goes on |
| Independent approval | somebody who took no part approved this exact content, under this policy, less than 90 days ago | is shown, and the version goes on |

The marks, the 90 days and the 30 days are made-up planning values in [`config/stage22.json`](../../../config/stage22.json).

**When a live version stops:** at once for a critical incident or a right that somebody ends. The other cases are found by the monitoring round. A person starts that round
through the API. Nothing runs it on a schedule yet.

## Data

| Table | Holds | Can it be edited? |
|---|---|---|
| `s22_cases` | one row per version, tool or retired system | No |
| `governance_events` | every step, with who did it | No |
| `s22_assets` | inventory. A change is a new row, so a past day can be shown | No |
| `s22_rights`, `s22_policies`, `s22_roles` | permissions, release rules, decision rights | No. A change is a new row |
| `s22_approvals`, `s22_exceptions` | who allowed what, and until when | No |
| `s22_incidents`, `s22_closures`, `s22_findings`, `s22_fixes` | what went wrong and how it was closed | No |
| `s22_archives`, `s22_deletions` | the archive of a retired system, and counts of what was deleted | No |
| `s22_refusals` | refused attempts | No |
| `s22_rows` | made-up note numbers and dates, without any text | Rows can be deleted, and the deletion is counted |

## What comes in and goes out

- **In:** exports of Stages 23, 24 and 28, checked against their checksums. A stage that cannot be read is listed as "not readable", never left out. Stage 22 keeps its own simulated clock. Its run is dated 2027-01-04, two days before the last step in Stage 28's export.
- **In:** the verdicts of Stage 29, a project of its own. On an empty output folder its export does not exist yet, and a stand-in marked SIMULATED ONLY answers. A real export that is damaged blocks the release and is never replaced by the stand-in.
- **Out:** eight files in [`exports/stage-22/`](../../../exports/stage-22/), listed in the [API contract](../../API_CONTRACT.md#stage-22-governance).

## The link to Stage 24's agent

A pause can call another stage. A drill connects it to Stage 24's agent on a copy of its records, and the agent is suspended until its own risk officer lets it back
([`pause_drill.json`](../../../reports/stage-22/pause_drill.json)). **The running app does not connect the two.** The assistant here and that agent are different systems.
