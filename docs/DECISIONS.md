# Decisions

How this repository was built, and why. The simulated business decisions are separate records, in `exports/stage-22/decisions.json`.

An AI coding assistant (Claude Code) drafted these. The owner approved D-01 to D-06, D-19 and D-23 on 2026-12-21, and decided D-75 on 2026-12-25. No review of
D-56 to D-60 is on record. The part about this stage says what the owner has reviewed there. Numbers follow the private working repository, so there are gaps. The missing ones are about other stages.

## Core

**D-01. Standard library only, one process, one SQLite file.** The app has no runtime dependencies. A reader can run it
offline with Python alone. The cost is a hand-written router and HTML templates. Revisit if a second service or more
than one writer is needed.

**D-02. State is the last event, never a separate field.** A restart recovers every case from the log. Database triggers
refuse edits and deletions on the append-only tables. The cost is that listing cases needs a join.

**D-03. Money is whole cents, rounded once, half away from zero.** Ratios stay exact until display. This keeps the two
$5,250 results equal instead of nearly equal.

**D-04. A simulated clock.** Nothing in the demo reads the real time, so two runs give identical files. Speed is the
exception. It is measured by `bench` and kept in its own report.

**D-05. Personas, not sign-in.** The app has a fixed list of identities to show who may do what, and each stage adds its own. This is not authentication, so
the server binds to this computer only and refuses any other host name.

**D-06. The manifest names the last commit that changed an input.** An export cannot contain the hash of the commit that
stores it. `code_dirty` says whether uncommitted changes were present.

**D-19. Notes are redacted before they are stored.** Email addresses, account numbers and phone numbers are removed first, so
they never reach the log or the exports. It works by pattern and can miss unusual formats.

**D-23. The snapshot is scanned before it is written.** Any finding blocks the whole export. The scan is pattern-based, so a
person should still read public files.

## Code that several stages share

**D-56. One list of stages.** The commands, server, snapshot and CI named Stages 23 and 24 one by one. Eight more stages would have edited the same lines, often
at the same time. A new stage now adds one entry to `meridian/stages/index.py` and its own files. We did not build a plugin system that finds stages
by itself: a list is easier to read, and the order matters, because each stage reads what earlier ones exported.

**D-57. The shared levers live in a child of the baseline.** A funding cut and a vendor price rise must change several stages under one scenario ID. The baseline
holds Ledgerline's assumptions and is never edited, so `SCN-FY27-GROUP` is its child. It must keep the baseline's seed, period, currency and boundary.

**D-75. Four statuses, and a note for made-up inputs.** A status is measured, projected, target or unverified. A planning input that somebody made up is
"unverified" with the note "assumption". It is not a fifth status. The publication scan lets "unverified" into a public file only with that note, in every file type.
Any other unverified figure still stops the snapshot. The owner decided this on 2026-12-25.

**D-58. One evidence ID holds one result.** `store` used to replace a record that had changed, which could turn an invalidated result back into a current
one. Now a new result needs a new ID. The demos rebuild from an empty database, so nothing else had to change.

**D-59. The group office is a tenant of its own.** Governance, assurance and the board belong to no division. Their people read published exports. The server
refuses them any division's case, like any other tenant.

## Stage 22, governance

**The owner approved the three recommendations, DEC-220001 to DEC-220003, on 2026-12-25, as recommended.** They are in [the decision record](stages/22/COMMITTEE_DECISION.md).
D-67 to D-74 below are how the code does it. An AI coding assistant (Claude Code) made them while building, and they are **drafted by AI, pending Vamsi's review**. Only the 30-day total in D-70 is confirmed, on 2026-12-26.

**D-67. Two versions, not one.** *(Drafted by AI, pending Vamsi's review.)* Version 1.1.0 is approved after its data right is fixed. Version 1.2.0 passes the same test and is refused, because its
assurance verdict says no. One version could not show both.

**D-68. An approval covers a hash.** *(Drafted by AI, pending Vamsi's review.)* It holds the build, the data rights, the data contracts and the policy version. If any of them changes, the approval
stops counting, and nobody has to remember to withdraw it.

**D-69. Some changes stop a live version, others only ask for a review.** *(Drafted by AI, pending Vamsi's review.)* A lost data right, a serious finding, a critical incident or a refused verdict stops it.
A critical incident, and a right that somebody ends, stop it at once. The rest stop it at the next monitoring round, which a person starts.
A new policy or an ended vendor review does not, because stopping also has a cost for customers.

**D-70. Only two checks can be excepted: the monitoring plan and the vendor review.** *(Drafted by AI, pending Vamsi's review. The 30-day total is confirmed.)* The exceptions for one check and one version last at most 30 days in total, so they cannot be renewed for ever. An exception cannot be granted by the submitter or
the reviewer, and whoever grants it cannot review.

**D-71. A broken verdict file blocks.** *(Drafted by AI, pending Vamsi's review.)* The stand-in is used only when there is no Stage 29 export at all. A damaged export is never replaced by it.

**D-72. The latest test counts, not the best one.** *(Drafted by AI, pending Vamsi's review.)* Otherwise a worse result after a fix would stay hidden.

**D-73. Outside rules start as pending.** *(Drafted by AI, pending Vamsi's review.)* No law or standard is mapped until somebody has read the current primary source. Three were read on 2026-12-25. The two
ISO/IEC standards stay unverified, because their text is sold and nobody has read it. A word check refuses texts that claim
more than an internal check.

**D-74. Group people never share a role name with a division.** *(Drafted by AI, pending Vamsi's review.)* The operations manager's role was first called "operator". Two addresses of Stage 24 checked only that
name, so this person could have run recovery and switched the simulated provider off in the bank. The role is now "release manager", and a test tries every group person. Those addresses now check
the division too.

## The real model run

**D-150. Real models are asked beside the apps, never inside them.** *(Drafted by AI, pending Vamsi's review.)* The runner has its own folder, needs a key and has caps. The apps call no model, and their saved results give the same files every time. So the exports stay as they were, and a note on six first pages points to the later result.

**D-154. Claude Sonnet 5.6 instead of the default where a wrong answer costs money (Stages 22, 23, 24, 27 and 29).** *(Drafted by AI, pending Vamsi's review.)* Claude Haiku 5.5 is the default because it is about 20 times cheaper. It missed both 95% floors in run 3, 121 of 150 critical cases against 150 of 150, and drafted 5 wrong refunds and 8 wrong declines in run 5. On payment tasks in run 1 its interval for critical ones starts under 95%. No model is released by this. Each one still goes through the gate of Stage 22.

## About this public copy

A script builds it from the private repository: this stage's files, one commit, and no history. This stage reads what earlier ones published, and its code uses some of
theirs. So the modules that are really imported are here too, unchanged except for one comment: Stage 23 (a payment ledger), Stage 24 (a dispute agent) and Stage 28 (an operations desk). The inventory reads their exports, and the pause drill runs Stage 24's agent. Their pages, documents, reports and own tests are not. The saved results come
out the same to the byte. The real model run is here with its cases, its answers and its scoring. The code that called the models needs a key, and it stayed in the private repository. The cost: `code_revision` in the exports names a commit that a reader cannot look up.
