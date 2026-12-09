# TRADE.md — owner: TRADE PLANNER — DRAFT TICKET, NOT SUBMITTED
Review: <folder> | Drafted (UTC): <ts>
| Field | Value |
|---|---|
| Instrument / venue | |
| Side | |
| Entry condition | |
| Stop | |
| Exits | |
| Proposed quantity | |
| Estimated planned loss (account ccy) | |
## Sizing
quantity = floor( (planned_loss_limit − est_costs) / (|entry − stop| × contract_multiplier × fx) / lot_step ) × lot_step, then min(quantity, position_cap)
Inputs, rounding, assumptions, UNKNOWN values:
## Fill / result (only from operator-supplied receipt)
