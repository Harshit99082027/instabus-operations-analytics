"""Operator payout reconciliation on SIMULATED bookings and payout files.
No real InstaBus data is used. Run: python3 analysis.py"""
import json, pathlib
import numpy as np, pandas as pd
rng=np.random.default_rng(7)
out=pathlib.Path(__file__).parent/"outputs"; out.mkdir(exist_ok=True)
n=42000
operators=[f"Operator {c}" for c in "ABCDEFGH"]
routes=["Delhi-Jaipur","Delhi-Chandigarh","Delhi-Lucknow","Jaipur-Udaipur","Delhi-Dehradun","Delhi-Agra"]
df=pd.DataFrame(dict(booking_id=[f"SIM{i:06d}" for i in range(n)],
 date=pd.date_range("2026-01-01",periods=90).repeat(n//90+1)[:n],
 operator=rng.choice(operators,n,p=[.22,.18,.15,.13,.11,.09,.07,.05]),
 route=rng.choice(routes,n),seats=rng.integers(1,5,n)))
df["fare_per_seat"]=rng.choice([449,499,549,649,699,899],n)
df["gross_inr"]=df.seats*df.fare_per_seat
df["commission_pct"]=df.operator.map({f"Operator {c}":p for c,p in zip("ABCDEFGH",[12,10,11,9,12,10,8,11])})
df["expected_payout_inr"]=(df.gross_inr*(1-df.commission_pct/100)).round(2)
# Simulate the operator payout file: most lines correct, some planted exception types
df["exception"]="matched"
roll=rng.random(n)
df.loc[roll<0.012,"exception"]="missing_payout"
df.loc[(roll>=0.012)&(roll<0.020),"exception"]="amount_mismatch"
df.loc[(roll>=0.020)&(roll<0.025),"exception"]="wrong_commission"
df.loc[(roll>=0.025)&(roll<0.028),"exception"]="duplicate_payout"
df["paid_inr"]=df.expected_payout_inr
m=df.exception=="missing_payout"; df.loc[m,"paid_inr"]=0
m=df.exception=="amount_mismatch"; df.loc[m,"paid_inr"]=(df.loc[m,"expected_payout_inr"]*rng.normal(0.94,0.03,m.sum())).round(2)
m=df.exception=="wrong_commission"; df.loc[m,"paid_inr"]=(df.loc[m,"gross_inr"]*0.92).round(2)
m=df.exception=="duplicate_payout"; df.loc[m,"paid_inr"]=(df.loc[m,"expected_payout_inr"]*2).round(2)
df["variance_inr"]=(df.paid_inr-df.expected_payout_inr).round(2)
df["days_to_pay"]=np.where(df.exception=="missing_payout",np.nan,rng.integers(2,12,n))
exc=df[df.exception!="matched"]
by_type=exc.groupby("exception").agg(bookings=("booking_id","size"),abs_variance=("variance_inr",lambda s:round(s.abs().sum())),
 net_variance=("variance_inr","sum")).reset_index()
by_op=df.groupby("operator").agg(bookings=("booking_id","size"),gross=("gross_inr","sum"),
 expected=("expected_payout_inr","sum"),paid=("paid_inr","sum"),
 exceptions=("exception",lambda s:(s!="matched").sum())).reset_index()
by_op["exception_rate_pct"]=(100*by_op.exceptions/by_op.bookings).round(2)
by_op["net_variance"]=(by_op.paid-by_op.expected).round(0)
summary=dict(simulated=True,bookings=n,operators=8,gross_inr=int(df.gross_inr.sum()),
 expected_payout_inr=int(df.expected_payout_inr.sum()),paid_inr=int(df.paid_inr.sum()),
 matched=int((df.exception=="matched").sum()),match_rate_pct=round(100*(df.exception=="matched").mean(),1),
 exceptions=int(len(exc)),exception_rate_pct=round(100*len(exc)/n,2),
 abs_variance_inr=int(exc.variance_inr.abs().sum()),net_variance_inr=int(df.variance_inr.sum()),
 missing=int((df.exception=="missing_payout").sum()),duplicates=int((df.exception=="duplicate_payout").sum()),
 duplicate_overpay_inr=int(df[df.exception=="duplicate_payout"].variance_inr.sum()),
 worst_operator=by_op.sort_values("exception_rate_pct").iloc[-1].operator,
 worst_operator_exception_pct=float(by_op.exception_rate_pct.max()),
 median_days_to_pay=float(np.nanmedian(df.days_to_pay)),
 recovered_at_85pct_inr=int(exc.variance_inr.abs().sum()*0.85))
df.head(1000).to_csv(out/"simulated_payout_reconciliation_sample.csv",index=False)
by_type.to_csv(out/"exceptions_by_type.csv",index=False)
by_op.to_csv(out/"operator_summary.csv",index=False)
(out/"summary.json").write_text(json.dumps(summary,indent=2))
(out.parent/"FINDINGS.md").write_text(f"""# Findings (simulated data)

- {summary['bookings']:,} simulated bookings worth Rs {summary['gross_inr']:,} gross; expected operator payout Rs {summary['expected_payout_inr']:,} at contracted commission rates of 8-12%.
- {summary['match_rate_pct']}% of lines matched exactly. The {summary['exceptions']:,} exceptions ({summary['exception_rate_pct']}%) carried Rs {summary['abs_variance_inr']:,} of absolute variance, which is the amount finance would chase manually without a daily reconciliation.
- {summary['missing']:,} bookings had no payout line at all and {summary['duplicates']:,} were paid twice, overpaying Rs {summary['duplicate_overpay_inr']:,}. Duplicates are pure leakage and the first control to automate.
- Exception rate was worst for {summary['worst_operator']} at {summary['worst_operator_exception_pct']}%, so operator follow-up should start there rather than with a blanket reminder to all eight operators.
- Median payout time was {summary['median_days_to_pay']:.0f} days. Clearing 85% of exception value within the month recovers or releases about Rs {summary['recovered_at_85pct_inr']:,}.

Action for operations: run this match daily, block duplicate booking IDs at payout-file upload, age exceptions by operator, and hold the next payout cycle only for operators above an agreed exception threshold.
""")
print(json.dumps(summary,indent=2))
