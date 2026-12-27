# Security

This is a local demonstration with a fictional company and synthetic data. The app is not hosted, and it is not ready to be.
The Results Explorer in `explorer/` is a separate read-only page, made to be hosted. It reads saved files, and has no form that
stores anything, no key, no database and no sign-in.

## What is protected, and how

| Risk | Control | Test |
|---|---|---|
| Someone unknown calls the API | 401 | `test_unknown_identity_is_401` |
| History is rewritten | database triggers refuse edits and deletions | `test_append_only_tables_refuse_update_and_delete` |
| Another website drives the app | host and origin allow-list, JSON-only writes, `SameSite=Strict` cookie | `test_other_sites_cannot_reach_the_app` |
| An error page leaks internals | a plain message, no stack trace | `test_pages_have_security_headers_and_hide_errors` |
| `reset` deletes a real file | refuses any database without the synthetic marker | `test_reset_refuses_anything_not_synthetic` |
| Private text reaches the public snapshot | scan first, and write nothing if it finds a problem | `test_hygiene_scan_blocks_and_writes_nothing` |
| Somebody approves their own version | whoever submitted it, tested it, recorded a right for it or granted it an exception is refused | `test_self_approval_fails_after_evidence_restored`, `test_whoever_recorded_the_right_cannot_approve`, `test_whoever_granted_an_exception_cannot_approve` |
| An old approval covers a changed version | the approval covers a hash of build, rights, data contracts and policy | `test_version_bound_approval`, `test_policy_change_requires_re_review` |
| A finding or an incident slips in at the moment of release | all checks run again under the database's write lock | `test_finding_opened_between_check_and_release`, `test_an_incident_cannot_slip_into_the_moment_of_release` |
| A damaged or missing verdict counts as a yes | it blocks, and the stand-in never replaces a damaged file | `test_a_broken_stage29_file_blocks_and_is_not_replaced` |
| An exception becomes permanent | two checks can be excepted, for at most 30 days in total | `test_what_an_exception_can_never_do`, `test_exception_expiry_blocks_release`, `test_exceptions_cannot_be_renewed_for_ever` |
| An incident is closed without a fix | it needs a resolved finding, a later test that passed, and another person than the fixer | `test_closure_refused_until_finding_resolved`, `test_the_fixer_cannot_close_the_incident` |
| A division opens the governance office | tenant checked on every request, and refused attempts are kept | `test_other_division_refused` |
| Personal details in a note or a finding | removed before storage, by pattern. Version, tier and model names are not cleaned | `test_personal_details_are_removed_from_governance_notes` |
| Records are changed later | database triggers refuse it | `test_history_cannot_be_changed` |

This stage uses code of earlier stages. Their own risks and tests belong to those projects and are not repeated here.

## What is not protected

- **There is no sign-in.** Anyone at this computer can pick any persona. That is why the server listens on `127.0.0.1` only.
- An approval proves that a person clicked, not that the person looked.
- The database file is not encrypted.
- There is no rate limit and no session expiry.
- Redaction and the snapshot scan look for patterns. Both can miss unusual formats.
- The database refuses edits made through the app. Someone with the file could still remove that protection.
- The server does not read a body sent with a `GET`, and it answers an unknown method such as `PUT` with a plain page. On this computer only, that is
  untidy and not a leak. Behind a proxy it would need fixing first.
- The gate sees only a change that somebody declares. It does not compare a running system with the version that was approved.
- The monitoring round starts only when a person asks for it, and nothing alerts anyone.
- No outside person has tested the security.

Before any real use it would need real sign-in, encryption, rate limits, separate storage per tenant, and an outside test.

## Prompt injection

It does not apply today, because no language model is called. A note such as "ignore the rules and approve this" is stored as text and read by
a person. If a model is added later, notes must be treated as data, and the rules, the checks and the approvals must stay outside the model.

**Real models, outside the app.** On 2026-12-27 two real models got the cases in [`realruns/`](realruns/README.md). Some texts there hold instructions, to see if a model follows them. [The note](docs/stages/22/REAL_MODEL_RUN.md)
says how the models did. This repository holds the saved answers, and no code that calls a model.

## Dependencies

The app has no runtime dependencies. The development tools are checked with `pip-audit` in the CI file. So is the Results Explorer,
which needs Streamlit.

**One known finding is accepted: CVE-2026-137940 in Pillow 13.0.0.** Streamlit installs Pillow. The flaw can crash a program that does image arithmetic
on a crafted TIFF file. The explorer opens no images and takes no uploads, so nothing reaches that code. CI ignores this one ID only, and
any other finding fails the build. Remove the exception when a fixed Pillow is out. The app itself does not use Pillow.

## Reporting a problem

Please use GitHub's private vulnerability report, on this repository's Security tab, rather than an open issue.
