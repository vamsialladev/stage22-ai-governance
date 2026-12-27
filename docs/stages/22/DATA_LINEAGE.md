# Data lineage and contracts

> Independent case study on a fictional company. All data is synthetic. People and approvals are simulated. These are illustrative internal rules of a fictional bank. They are not legal advice, legal approval or certification.

```mermaid
flowchart LR
  c["Customer writes a note"] --> log["Dispute case log, the record of truth"]
  a["Analyst writes a note"] --> log
  log --> notes["Dispute notes, AST-220003"]
  bank["Bank and ledger feeds, Stage 23"] --> pay["Matched payments, AST-220004"]
  pay --> notes
  notes --> model["Dispute reason model, simulated, AST-220002"]
  model --> assistant["Payment dispute assistant, AST-220001"]
  pay --> assistant
  assistant --> person["Analyst decides"]
```

| Dataset | Record of truth | Allowed use | Licence | Kept for | Deletion | Right to use |
|---|---|---|---|---|---|---|
| Dispute notes | The dispute case log | Handling the dispute | Own data, written by customers and staff | 730 days | By record, checked afterwards | Current until 2027-06-30. The privacy lead confirmed that suggesting a reason to an analyst is part of dispute handling, in writing (simulated) |
| Matched payments | Stage 23 exports | Reconciliation and disputes | Own data | 2,555 days | By period | Current until 2027-12-31. The data owner agreed to use in dispute tools, in writing (simulated) |

## Words

- **Dispute:** A customer says a payment or a charge is wrong.
- **Dispute reason:** One of the fixed reasons in the refund policy.
- **Right to use:** A written permission for one purpose, with an end date.
