# API contract

Version 1. The server is [`meridian/web/server.py`](../meridian/web/server.py). It listens on `127.0.0.1` only, and all data is synthetic. Other projects
read the [export files](../exports/stage-22/), not this API. Money is in whole US cents, in fields that end in `_minor`. Rates are in basis points, in fields that end in `_bp`.

## Identity

Send `X-Meridian-User: <user id>`. Pages use a `persona` cookie instead. The IDs are in
[`config/identities.json`](../config/identities.json). They are simulated personas, **not authentication**.

## Stage 22, governance

Addresses begin with `/api/v1/stage22`. Only people of the group office get in. Reasons and notes hold 5 to 500 characters. A finding, a right or an exception has no
action key: the same one from the same person has one effect. [`test_s22_pipeline.py`](../tests/integration/test_s22_pipeline.py) checks this part over HTTP.

| Route | Who | Body |
|---|---|---|
| `GET /submissions`, `/submissions/{id}`, `/export` | group office | none |
| `GET /inventory?on=` | group office | none. `on` shows the inventory and the decision rights at a past moment |
| `POST /submissions` | engineering lead | `action_key`, `version`, `change`, `model`, `tier`, `human_review`, `monitoring_plan` |
| `POST /submissions/{id}/test` | engineering lead | `action_key`, `cases`, `passed` |
| `POST /submissions/{id}/validate` | engineering lead, release manager, model risk officer | `action_key` |
| `POST /submissions/{id}/review` | model risk officer who took no part | `action_key`, `outcome` (`approved`, `refused`), `reason` |
| `POST /submissions/{id}/exceptions` | audit lead, committee | `item`, `reason`, `owner`, `days` (1 to 30, and at most 30 in total for one check and one version). Two checks can be excepted |
| `POST /submissions/{id}/release`, `/resume` | release manager | `action_key`. 409 lists every check that is open |
| `POST /incidents` | group office | `action_key`, `case_id`, `severity`, `source`, `text` |
| `POST /findings`, `/findings/{id}/resolve` | audit lead or risk officer; engineering lead or release manager | `about`, `severity`, `text`; `cause`, `fix` |
| `POST /incidents/{id}/close` | model risk officer who did not fix it | `action_key`, `note`. 409 without a fix and a passed test after it |
| `POST /assets/{id}/rights` | engineering lead, audit lead | `status`, `basis`, `until`. Ending a right stops every live version that uses the data |
| `POST /assets/{id}/retire` | release manager | `action_key`, `access_revoked` |
| `POST /tools/unapproved`, `/tools/{id}/step` | group office; audit lead or risk officer | `action_key`, `name`, `used_for`; `action_key`, `step`, `note` |
| `POST /monitoring-round` | release manager, audit lead | none |

Export: `exports/stage-22/`. Stage 29 answers with `exports/stage-29/release_verdicts.json`: `subject`, `version`, `artifact_hash`, `verdict`
(`allowed` or `refused`), `reason` and `expires_at`. On an empty output folder, `fixtures/upstream/stage-29/release_verdicts.json` stands in (SIMULATED ONLY).

## Answers and errors

Errors look like `{"error": {"code": "...", "message": "..."}}`.

| Status | Code | Meaning | What the caller should do |
|---|---|---|---|
| 200 | | read, or a repeat of a finished action | nothing |
| 201 | | a new action was recorded | keep the receipt |
| 400 | `invalid_request`, `invalid_scenario` | bad field, value or JSON | fix it, then send a new action key |
| 401 | `unknown_identity` | no known identity | send one |
| 403 | `not_allowed` | wrong role, tenant or customer, or not independent | another person must act |
| 403 | `not_local` | wrong host name or origin | use `localhost` |
| 404 | `not_found` | no such case, report or address | check the ID |
| 409 | `action_key_conflict` | the key was used for a different request | send a new key |
| 409 | `invalid_state` | the case is not in a state that allows this | read the case again |
| 500 | `server_error` | our fault. Nothing was saved | send the same key again |

`GET /api/v1/health` answers anyone on this computer with `status`, `version` and the number of cases. `POST /session` switches persona.
