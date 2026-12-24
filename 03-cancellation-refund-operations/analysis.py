"""Cancellation and refund operations on SIMULATED bookings.
No real InstaBus data is used. Run: python3 analysis.py"""
import json, pathlib
import numpy as np, pandas as pd
rng=np.random.default_rng(99)
out=pathlib.Path(__file__).parent/"outputs"; out.mkdir(exist_ok=True)
n=38000
df=pd.DataFrame(dict(booking_id=[f"SIM{i:06d}" for i in range(n)],
 route=rng.choice(["Delhi-Jaipur","Delhi-Chandigarh","Delhi-Lucknow","Jaipur-Udaipur","Delhi-Dehradun","Delhi-Agra"],n),
 channel=rng.choice(["App","Web","Partner"],n,p=[.55,.30,.15]),
 seats=rng.integers(1,5,n),fare_per_seat=rng.choice([449,499,549,649,699,899],n),
 lead_days=rng.integers(0,31,n)))
df["gross_inr"]=df.seats*df.fare_per_seat
p_cancel=np.clip(0.16-0.003*df.lead_days+rng.normal(0,0.02,n),0.03,0.30)
df["cancelled"]=rng.random(n)<p_cancel
c=df[df.cancelled].copy()
c["reason"]=rng.choice(["Passenger plan change","Operator cancelled trip","Schedule change","Payment failed after booking"],
 len(c),p=[.62,.14,.15,.09])
c["hours_before_departure"]=rng.choice([2,6,12,30,60,120,240],len(c),p=[.10,.14,.18,.24,.17,.10,.07])
def policy_pct(r):
    if r.reason in ("Operator cancelled trip","Payment failed after booking"): return 100
    h=r.hours_before_departure
    return 90 if h>=48 else 75 if h>=24 else 50 if h>=12 else 25 if h>=6 else 0
c["policy_refund_pct"]=c.apply(policy_pct,axis=1)
c["policy_refund_inr"]=(c.gross_inr*c.policy_refund_pct/100).round(2)
# Actual refunds: mostly policy, some over/under-refund errors
err=rng.random(len(c)); c["actual_refund_inr"]=c.policy_refund_inr
over=err<0.03; c.loc[over,"actual_refund_inr"]=(c.loc[over,"gross_inr"]).round(2)
under=(err>=0.03)&(err<0.055); c.loc[under,"actual_refund_inr"]=(c.loc[under,"policy_refund_inr"]*0.8).round(2)
c["refund_variance_inr"]=(c.actual_refund_inr-c.policy_refund_inr).round(2)
c["refund_days"]=np.clip(rng.normal(4.2,2.4,len(c))+(c.reason=="Operator cancelled trip")*2.5,0.5,14).round(1)
c["sla_breach"]=c.refund_days>5
c["support_tickets"]=np.where(c.sla_breach,rng.integers(1,4,len(c)),rng.choice([0,0,0,1],len(c)))
by_reason=c.groupby("reason").agg(cancellations=("booking_id","size"),gross=("gross_inr","sum"),
 refunded=("actual_refund_inr","sum"),median_refund_days=("refund_days","median"),
 sla_breach_pct=("sla_breach",lambda s:round(100*s.mean(),1)),
 tickets=("support_tickets","sum")).reset_index()
op=c[c.reason=="Operator cancelled trip"]
summary=dict(simulated=True,bookings=n,cancellations=int(len(c)),cancel_rate_pct=round(100*len(c)/n,1),
 gross_cancelled_inr=int(c.gross_inr.sum()),refunded_inr=int(c.actual_refund_inr.sum()),
 refund_share_of_gross_pct=round(100*c.actual_refund_inr.sum()/c.gross_inr.sum(),1),
 operator_cancels=int(len(op)),operator_cancel_share_pct=round(100*len(op)/len(c),1),
 operator_median_refund_days=float(op.refund_days.median()),
 overall_median_refund_days=float(c.refund_days.median()),
 sla_breaches=int(c.sla_breach.sum()),sla_breach_pct=round(100*c.sla_breach.mean(),1),
 support_tickets=int(c.support_tickets.sum()),
 over_refund_inr=int(c[c.refund_variance_inr>0].refund_variance_inr.sum()),
 under_refund_inr=int(-c[c.refund_variance_inr<0].refund_variance_inr.sum()),
 late_cancels_under_12h=int((c.hours_before_departure<12).sum()),
 tickets_avoided_auto_refund=int(op.support_tickets.sum()*0.6))
df.head(1000).to_csv(out/"simulated_bookings_sample.csv",index=False)
c.head(1000).to_csv(out/"simulated_cancellations_refunds_sample.csv",index=False)
by_reason.to_csv(out/"cancellations_by_reason.csv",index=False)
(out/"summary.json").write_text(json.dumps(summary,indent=2))
(out.parent/"FINDINGS.md").write_text(f"""# Findings (simulated data)

- {summary['cancellations']:,} of {summary['bookings']:,} simulated bookings cancelled ({summary['cancel_rate_pct']}%), returning Rs {summary['refunded_inr']:,} of Rs {summary['gross_cancelled_inr']:,} gross, or {summary['refund_share_of_gross_pct']}% under the policy slabs.
- Operator-cancelled trips were {summary['operator_cancels']:,} cases ({summary['operator_cancel_share_pct']}% of cancellations) but took a median {summary['operator_median_refund_days']:.1f} days to refund against {summary['overall_median_refund_days']:.1f} days overall: the passengers least at fault waited longest.
- {summary['sla_breaches']:,} refunds ({summary['sla_breach_pct']}%) breached a 5-day SLA and the queue generated {summary['support_tickets']:,} support tickets, so slow refunds create a second cost in support time.
- Policy errors leaked Rs {summary['over_refund_inr']:,} in over-refunds while under-refunding Rs {summary['under_refund_inr']:,}, a trust risk even where the net number looks small.
- {summary['late_cancels_under_12h']:,} cancellations landed under 12 hours before departure, too late to reliably resell the seat, which links refund policy back to inventory fill.

Action for operations: auto-approve 100% refunds the moment an operator cancels a trip (avoiding an estimated {summary['tickets_avoided_auto_refund']:,} tickets in this simulation), show the policy slab before payment, and review SLA breaches daily by reason, not in aggregate.
""")
print(json.dumps(summary,indent=2))
