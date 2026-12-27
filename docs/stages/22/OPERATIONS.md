# Operations

The bank is fictional and the data is synthetic. This runs on one computer. No service level is promised to anyone.

## Targets and measurements

The targets are proposals for a pilot.

| Objective | Target | Measured |
|---|---|---|
| Versions released with an open check | 0 | 0 of 2 versions in the demo run: 1.1.0 was released after its open check was fixed, 1.2.0 was refused (synthetic · measured, [release_story.json](../../../reports/stage-22/release_story.json)) |
| Steps that must be refused, tried in the run | all refused | 5 of 5 (synthetic · measured, EV-220005 in [evidence.json](../../../exports/stage-22/evidence.json)) |
| Notes older than the limit after a deletion | 0 | 0 left, 6 deleted, in [scenario 06](../../../reports/stage-22/scenarios_observed.json) |
| Time from submission to decision | not set | not measured yet |
| Time from a critical incident to the stop | the same step | the same step, on one computer (`test_independent_approval_then_incident_pauses`) |
| Time to open a page | not set | not measured yet |

## What to watch

Nothing alerts anyone today, and nothing runs on a schedule. The limits are proposals.

| Signal | Where | Act when |
|---|---|---|
| Monitoring round | `POST /api/v1/stage22/monitoring-round`. No page starts it | once a working day |
| Checks that no longer hold | **Release** page | any row says No on a live version |
| Review of the host | the case page | it ends within 30 days. It ends on 2027-01-31 |
| Findings and tools | **Queue** page | a serious finding or a reported tool waits longer than 5 working days |
| Outside rules | **Outside rules** page | a review date passes. The row then goes back to pending |
| Refused attempts | table `s22_refusals`. No page shows it yet | the same person comes back |

## When something fails

| What happens | What the app does | Test |
|---|---|---|
| The test passed and a data right is missing | blocked, with the reason | `test_98_percent_blocked_without_rights_evidence` |
| A finding arrives between the check and the release | the release is refused | `test_finding_opened_between_check_and_release` |
| An incident arrives at the moment of release | it waits for the write, then stops the version | `test_an_incident_cannot_slip_into_the_moment_of_release` |
| A permission is taken back | the live version stops in the same step | `test_rights_withdrawn_after_release_pauses` |
| A permission runs out and nobody touches anything | the next round stops the version | `test_a_right_that_runs_out_pauses_at_the_next_round` |
| A serious finding is opened on a live version | the next round stops the version | `test_a_serious_finding_stops_a_live_version_at_the_next_round` |
| The release policy changes | old approvals stop counting. A live version goes on until it is reviewed | `test_policy_change_requires_re_review`, `test_policy_change_while_live_asks_for_a_review_and_does_not_stop_it` |
| An exception ends on a weekend | the check fails again, and the next round shows it | `test_an_exception_that_ends_on_a_weekend_shows_up_in_the_round` |
| The verdict file is damaged | no release. The stand-in does not step in | `test_a_broken_stage29_file_blocks_and_is_not_replaced` |
| Another stage's export is missing | it is listed as not readable | `test_a_missing_upstream_export_is_listed_and_never_counted_as_fine` |
| The same request is sent twice | one effect | `test_the_same_request_twice_has_one_effect`, `test_the_same_finding_right_or_exception_twice_has_one_effect` |
| Somebody keeps renewing an exception | refused after 30 days in total | `test_exceptions_cannot_be_renewed_for_ever` |

## Stop, fix and start again

1. **Stop:** report a critical incident on the version's page. Everybody in the group office can.
2. **Fix:** the engineering lead resolves the finding with its cause and its fix, then records a new test.
3. **Close:** the model risk officer closes the incident. It is refused while the finding is open, or without a passed test after the fix.
4. **Start again:** the operations manager resumes. All nine checks run again.

If the version cannot be fixed, the plan is to go back to version 1.0.0, which uses no model. **That switch is a plan. The app only pauses.**

## Back up, restore and roll back

- **Demo data** needs no backup. `python -m meridian demo` rebuilds it.
- **The archive of a retired system** is read back and compared with its hash before the system counts as retired (`test_retirement_requires_closed_dependencies_and_findings`).
- **Restoring a copy of the database** was not tested for this stage.
- **The software:** go back to the commit before. Stages 23, 24, 25 and 28 do not read anything from Stage 22. Stage 29, a project of its own, does.
