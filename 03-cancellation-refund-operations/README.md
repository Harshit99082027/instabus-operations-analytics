# Cancellation and Refund Operations: Policy, SLA and Leakage

> Simulated data only. This project was built to demonstrate an operations
> analytics workflow for a bus travel marketplace. It uses no real InstaBus
> or operator data, and every number comes from running `analysis.py`.

## Question
Are refunds following policy, reaching passengers on time, and where do they leak money or create support tickets?

## Method
38,000 simulated bookings with cancellations by reason and hours before departure. Policy refund slabs are applied, actual refunds are compared with policy, and refund time, SLA breaches and support tickets are measured by reason.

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
