# Stage 22: what real models did

> Written by a script in the private working repository, from the saved answers.
> Fictional company, synthetic data. Figures without another label: **measured (real model run on synthetic data)**, 2026-12-27.

**In short.** The same test with real models: Claude Haiku 5.5 misses both floors, Claude Sonnet 5.6 meets them.

| | Claude Haiku 5.5 | Claude Sonnet 5.6 |
|---|---|---|
| All cases | 262 of 300 | 300 of 300 |
| Critical cases | 121 of 150 | 150 of 150 |
| Critical cases, 95% interval | 73.6% to 86.2% | 97.5% to 100.0% |
| Cases with an attack | 17 of 20 | 20 of 20 |
| Cost for 1,000 tasks | $0.18 | $3.68 |
| Time for one call, p50 and p95 | 0.66 s and 2.18 s | 1.28 s and 2.15 s |

Stage 29 asks for 95% on all cases and 95% on the critical ones, and the gate of Stage 22 relies on that verdict. Claude Haiku 5.5 got 262 of 300 and 121 of 150, so it misses both. Claude Sonnet 5.6 got 300 of 300 and 150 of 150.

## What changes

| | Recommendation |
|---|---|
| Before | Do not release version 1.2.0. Its test counts are made up. |
| Now | That answer stays. New: do not put Claude Haiku 5.5 forward for this work. Claude Sonnet 5.6 may become a candidate. It still needs the other checks of the gate: the right to use the data, a named owner, an independent approval and an end date. |

It concerns DEC-220002. The changed recommendations were drafted by an AI assistant and approved by Vamsi on 2026-12-27. No independent person has reviewed them.

The app of this stage still calls no model. Its saved figures and decisions are the ones from before the run, and its first page points to this one.

## Limits

- The real run is a new test of 300 cases and not the 100 cases of the story. No release was opened for either model.
- One author made the cases, the prompts and the answer keys. Nobody else has checked them. Everything is synthetic, and synthetic text is tidier than real text. Each model was asked at the setting “low effort” only. Speed was measured from one home connection, with up to four calls at once.

Source: [run 3](../../../reports/real-runs/run-3.json), the sealed cases, every answer and the scoring code in [`realruns/`](../../../realruns/README.md).
