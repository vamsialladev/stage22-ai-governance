# Committee decision record

> Independent case study on a fictional company. All data is synthetic. People and approvals are simulated. These are illustrative internal rules of a fictional bank. They are not legal advice, legal approval or certification.

**Later:** real models were asked the same question on 2026-12-27, and that changed or added to the advice: [what they did](REAL_MODEL_RUN.md). This page shows the result from before that run.

**Status: Recommendation approved by the owner of this project on 2026-12-25. The simulated model risk officer has not decided on it yet, and no independent person has reviewed it. The approvals inside the demo run are scripted.**

## DEC-220001: May the bank release version 1.1.0 of the payment assistant?

**Release version 1.1.0, now that all four conditions hold.** 98 of 100 reached the pass mark of 98%, and the version was still blocked. No current right to use the data. Dispute notes: The notice to customers names dispute handling. It does not say whether a model may read the notes. It was released only after the right was on record and somebody else had approved it.

| Option | Decision | Why |
|---|---|---|
| Release only with current data rights, an independent approval, no serious finding and an allowing verdict | Chosen | Each of the four can fail while the test still passes. |
| Release on the 98% test alone | Not chosen | Nobody could show the right to use the dispute notes. |
| Release for 30 days while the right is traced | Not chosen | If the right turns out not to exist, the use cannot be undone. |

- **Disagreement (simulated):** The engineering lead wanted a 30-day release while the right was traced. The answer: a use of customers' notes cannot be taken back.
- **For customers:** A person decides every dispute. A complaint can open an incident and stop the assistant.
- **We go back if:** A critical incident, a right that ends, or a verdict that changes: back to version 1.0.0, which uses no model.
- **Who:** recommended by Engineering lead (simulated), to be decided by Model risk officer (simulated), run by Payments operations manager (simulated), appeals to AI governance committee (simulated)
- **Evidence:** EV-220001, EV-220005. Review on 2027-04-07. Ends 2027-07-05

## DEC-220002: May the bank release the cheaper version 1.2.0?

**Do not release version 1.2.0.** 98 of 100 pass overall, and 8 of 10 of the critical ones. An approval of 1.1.0 does not cover 1.2.0. The verdict comes from Stage 29, which has the same author as this stage.

| Option | Decision | Why |
|---|---|---|
| Refuse it and keep 1.1.0 | Chosen | The critical cases miss their floor: 8 of 10, and 95% is needed. |
| Release it, because 98 of 100 pass overall | Not chosen | The average hides the refunds of $2,000 or more. |
| Release it for small refunds only | Not chosen | That is another product. It needs its own version, test and verdict. |

- **Disagreement (simulated):** The payments operations manager wanted the saving now. The answer: a saving per case does not pay for wrong large refunds.
- **For customers:** Customers with large disputes keep the version that passed those cases.
- **We go back if:** Not released, so there is nothing to roll back. A new version starts again from the test.
- **Who:** recommended by Engineering lead (simulated), to be decided by Model risk officer (simulated), run by Payments operations manager (simulated), appeals to AI governance committee (simulated)
- **Evidence:** EV-220002, EV-220003, EV-220004. Review on 2027-04-07. Ends 2027-07-05

## DEC-220003: May the legacy FAQ bot be switched off?

**Retire the bot and keep its archive for one year.** The first try was refused: Not retired. Still used by Customer help page. Open: FND-220002. After that the archive was read back. Next duty: delete the archive and record it, by 2028-01-04.

| Option | Decision | Why |
|---|---|---|
| Retire it after its dependency, its finding and its archive are dealt with | Chosen | Nothing points to it, and its answers can still be read. |
| Switch it off today | Not chosen | The help page would send visitors nowhere. |
| Leave it running | Not chosen | Two answers are out of date and nobody owns them. |

- **Disagreement (simulated):** The auditor asked for a two-year archive. The answer: the bot kept no customer data.
- **For customers:** Visitors see a phone number and reach a person.
- **We go back if:** If calls about the same questions cannot be answered, publish the answers as a page.
- **Who:** recommended by Engineering lead (simulated), to be decided by Model risk officer (simulated), run by Payments operations manager (simulated), appeals to AI governance committee (simulated)
- **Evidence:** EV-220006. Review on 2027-04-07. Ends 2027-07-05
