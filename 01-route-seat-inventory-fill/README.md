# Route and Seat Inventory Fill Analytics

> Simulated data only. This project was built to demonstrate an operations
> analytics workflow for a bus travel marketplace. It uses no real InstaBus
> or operator data, and every number comes from running `analysis.py`.

## Question
Which departures leave with empty seats, and where does a small price or supply action recover the most revenue?

## Method
90 days of simulated departures across 10 intercity routes: capacity, seats booked, fare, operator, slot and weekend flag. Fill, empty seats and revenue per available seat are computed by route and slot, sub-55% departures are isolated, and a fare-nudge scenario is sized.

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
