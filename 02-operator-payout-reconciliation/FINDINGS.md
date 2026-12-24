# Findings (simulated data)

- 42,000 simulated bookings worth Rs 65,581,540 gross; expected operator payout Rs 58,635,461 at contracted commission rates of 8-12%.
- 97.3% of lines matched exactly. The 1,136 exceptions (2.7%) carried Rs 872,893 of absolute variance, which is the amount finance would chase manually without a daily reconciliation.
- 486 bookings had no payout line at all and 114 were paid twice, overpaying Rs 168,143. Duplicates are pure leakage and the first control to automate.
- Exception rate was worst for Operator H at 3.2%, so operator follow-up should start there rather than with a blanket reminder to all eight operators.
- Median payout time was 7 days. Clearing 85% of exception value within the month recovers or releases about Rs 741,959.

Action for operations: run this match daily, block duplicate booking IDs at payout-file upload, age exceptions by operator, and hold the next payout cycle only for operators above an agreed exception threshold.
