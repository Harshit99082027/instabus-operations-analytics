# InstaBus Operations Analytics (simulated)

Three operations analytics projects for a bus travel marketplace, built by
Harshit Kumar. **All data is simulated** with fixed random seeds; no real
InstaBus, operator or passenger data is used. Every number in each
`FINDINGS.md` is produced by running that project's `analysis.py`.

1. `01-route-seat-inventory-fill` - fill, empty seats and revenue per
   available seat by route and slot, with a fare-nudge scenario.
2. `02-operator-payout-reconciliation` - booking-to-payout matching at
   contracted commission, with exception types valued by operator.
3. `03-cancellation-refund-operations` - refund policy compliance, SLA
   breaches, leakage and support-ticket load by cancellation reason.

Run any project with `python3 analysis.py` inside its folder.
