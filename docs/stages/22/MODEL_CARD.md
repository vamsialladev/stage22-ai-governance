# Model card: payment dispute assistant

> Independent case study on a fictional company. All data is synthetic. People and approvals are simulated. These are illustrative internal rules of a fictional bank. They are not legal advice, legal approval or certification.

## What it would do

Version 1.1.0 suggests one of the fixed dispute reasons to an analyst, from the note in the case. A person decides every
dispute. It never sends money, and it never writes to a customer. **It has not been built. No model was run.**

## What it was tested on

| Version | Payment test | Stage 29's sealed set, overall | Critical cases | Verdict |
|---|---|---|---|---|
| 1.1.0 | 98 of 100 | 96 of 100 | 10 of 10 | allowed |
| 1.2.0 | 98 of 100 | 98 of 100 | 8 of 10 | refused |

These are two different test sets, so both figures of a version can be true. **All counts are made up. They are not the accuracy of any model.** The verdicts come from Stage 29, which has the same author.

## Limits

- Ten critical cases are too few to prove 95%, even when all ten pass.
- Notes in other languages than English are not tested.
- A note with two reasons goes to a person.
- Cost and speed: not measured yet.
