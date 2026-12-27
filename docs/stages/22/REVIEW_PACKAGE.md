# Review package

What to inspect, and what is not proven. The bank is fictional, all data is synthetic and all roles are simulated.

**Independent review: pending.** The owner approved [the three recommendations](COMMITTEE_DECISION.md) on 2026-12-25. That is not an independent review. The technical
choices, D-67 to D-74, were drafted by an AI coding assistant, and the owner has not gone through them one by one.

| Area | What to read | What backs it up | Not proven |
|---|---|---|---|
| Decision | [Decision record](COMMITTEE_DECISION.md), [model card](MODEL_CARD.md) | `test_the_story_from_blocked_to_running_again`, `test_scenarios_04_05_06` | that the marks of 95%, 98% and 99% are the right ones. They are made up |
| Release gate | [Architecture](ARCHITECTURE.md#the-nine-checks) | `test_98_percent_blocked_without_rights_evidence`, `test_version_bound_approval`, `test_finding_opened_between_check_and_release` | a real release. Nothing is switched on |
| Independence | [D-68 and D-70](../../DECISIONS.md#stage-22-governance) | `test_self_approval_fails_after_evidence_restored`, `test_whoever_recorded_the_right_cannot_approve`, `test_the_fixer_cannot_close_the_incident` | that a real reviewer looks before approving |
| Assurance | [D-71](../../DECISIONS.md#stage-22-governance) | `test_a_broken_stage29_file_blocks_and_is_not_replaced`, `test_a_verdict_for_another_build_does_not_count` | the verdicts themselves. They come from Stage 29, which has the same author |
| Data | [Data lineage](DATA_LINEAGE.md), [four assessments](ASSESSMENTS.md) | `test_deletion_is_counted_again_afterwards`, `test_rights_withdrawn_after_release_pauses` | deletion in backups or at a host. Only made-up note numbers were deleted |
| Outside rules | [Register](applicability.csv) | `test_applicability_register_never_claims_certification` checks the words. It cannot check the reading | the reading itself. An AI assistant read three sources on 2026-12-25. No lawyer has checked it |
| Access | [Security](../../../SECURITY.md) | `test_other_division_refused` | sign-in. Anyone at this computer can pick any person |
| Pages | [Walkthrough](WALKTHROUGH.md) | `test_from_a_good_test_to_a_paused_version`, `test_review_with_the_keyboard_only`, `test_governance_pages_pass_axe` | screen-reader use, and browsers other than Chromium |

Scenarios: 3 of 3 (synthetic · measured, [scenarios_observed.json](../../../reports/stage-22/scenarios_observed.json)). The same author wrote the rules, the cases and the expected answers.

## For a human reviewer

1. Follow the [walkthrough](WALKTHROUGH.md) and try to release a version that you approved yourself.
2. Open the three official sources in the [register](applicability.csv) and compare them with our notes.
3. Read [DEC-220002](COMMITTEE_DECISION.md). Would you also refuse the cheaper version?
4. Ten critical cases are few. Would you accept a verdict that rests on them?
