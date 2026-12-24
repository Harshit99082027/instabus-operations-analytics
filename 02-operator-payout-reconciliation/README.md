# Operator Payout Reconciliation and Exception Ageing

> Simulated data only. This project was built to demonstrate an operations
> analytics workflow for a bus travel marketplace. It uses no real InstaBus
> or operator data, and every number comes from running `analysis.py`.

## Question
Does every booking pay the operator exactly once, at the contracted commission, and what is stuck when it does not?

## Method
42,000 simulated bookings with operator-specific commission rates are matched line by line against a simulated payout file containing missing, duplicate, mismatched and wrong-commission lines. Exceptions are valued and ranked by operator.

## Run
```bash
python3 analysis.py
```
Outputs land in `outputs/` (summary CSVs, a 1,000-row sample extract and `summary.json`; the full simulated dataset regenerates in memory on each run), and the
headline read-out is written to `FINDINGS.md`.

## What I would do with real data
Replace the simulation block with booking, inventory and payout extracts,
keep the same checks and definitions, and review exceptions daily with
operations rather than at month end.
