# Findings (simulated data)

- 4,454 of 38,000 simulated bookings cancelled (11.7%), returning Rs 4,933,613 of Rs 6,938,589 gross, or 71.1% under the policy slabs.
- Operator-cancelled trips were 663 cases (14.9% of cancellations) but took a median 6.7 days to refund against 4.6 days overall: the passengers least at fault waited longest.
- 1,871 refunds (42.0%) breached a 5-day SLA and the queue generated 4,401 support tickets, so slow refunds create a second cost in support time.
- Policy errors leaked Rs 60,999 in over-refunds while under-refunding Rs 23,009, a trust risk even where the net number looks small.
- 1,048 cancellations landed under 12 hours before departure, too late to reliably resell the seat, which links refund policy back to inventory fill.

Action for operations: auto-approve 100% refunds the moment an operator cancels a trip (avoiding an estimated 642 tickets in this simulation), show the policy slab before payment, and review SLA breaches daily by reason, not in aggregate.
