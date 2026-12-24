"""Route and seat inventory fill analytics on SIMULATED bus departures.
No real InstaBus data is used. Run: python3 analysis.py"""
import json, pathlib
import numpy as np, pandas as pd
rng=np.random.default_rng(42)
out=pathlib.Path(__file__).parent/"outputs"; out.mkdir(exist_ok=True)
routes=[("Delhi-Jaipur",280,549),("Delhi-Chandigarh",250,499),("Gurugram-Jaipur",260,529),
("Delhi-Lucknow",550,899),("Jaipur-Udaipur",400,699),("Delhi-Dehradun",260,549),
("Lucknow-Kanpur",90,249),("Delhi-Agra",230,449),("Jaipur-Jodhpur",340,649),("Chandigarh-Manali",300,799)]
operators=["Operator A","Operator B","Operator C","Operator D","Operator E"]
rows=[]
for day in pd.date_range("2026-01-01",periods=90):
    weekend=day.dayofweek>=4
    for route,km,base_fare in routes:
        for dep in range(rng.integers(2,6)):
            cap=int(rng.choice([36,40,45,49]))
            route_pop={"Delhi-Jaipur":0.82,"Delhi-Chandigarh":0.78,"Gurugram-Jaipur":0.74,"Delhi-Lucknow":0.70,
                       "Jaipur-Udaipur":0.66,"Delhi-Dehradun":0.72,"Lucknow-Kanpur":0.58,"Delhi-Agra":0.64,
                       "Jaipur-Jodhpur":0.61,"Chandigarh-Manali":0.69}[route]
            fill=np.clip(rng.normal(route_pop+(0.09 if weekend else 0)+(0.04 if dep in (0,3) else -0.03),0.13),0.18,0.99)
            booked=int(round(cap*fill)); fare=round(base_fare*rng.normal(1.0,0.07))
            rows.append(dict(date=day.date(),route=route,distance_km=km,operator=rng.choice(operators),
                departure_slot=["06:00","09:30","14:00","21:30","23:00"][dep],weekend=weekend,
                capacity=cap,seats_booked=booked,empty_seats=cap-booked,fill_pct=round(100*booked/cap,1),
                avg_fare_inr=fare,revenue_inr=booked*fare))
df=pd.DataFrame(rows)
df["revenue_per_available_seat"]=df.revenue_inr/df.capacity
route=df.groupby("route").agg(departures=("route","size"),capacity=("capacity","sum"),booked=("seats_booked","sum"),
    empty=("empty_seats","sum"),revenue=("revenue_inr","sum")).reset_index()
route["fill_pct"]=(100*route.booked/route.capacity).round(1)
route["rev_per_avail_seat"]=(route.revenue/route.capacity).round(0)
route=route.sort_values("fill_pct")
low=df[df.fill_pct<55]
# Scenario: 10% fare nudge + listing push on low-fill departures lifts fill by 9 pp, capped at 85%
scenario_extra=int((np.minimum(low.capacity*0.85,low.seats_booked+low.capacity*0.09)-low.seats_booked).sum())
scenario_rev=int((scenario_extra*low.avg_fare_inr.mean()*0.90))
summary=dict(simulated=True,departures=int(len(df)),routes=int(df.route.nunique()),days=90,
 capacity=int(df.capacity.sum()),booked=int(df.seats_booked.sum()),empty_seats=int(df.empty_seats.sum()),
 overall_fill_pct=round(100*df.seats_booked.sum()/df.capacity.sum(),1),
 revenue_inr=int(df.revenue_inr.sum()),
 rev_per_avail_seat_inr=round(df.revenue_inr.sum()/df.capacity.sum()),
 low_fill_departures=int(len(low)),low_fill_share_pct=round(100*len(low)/len(df),1),
 weekend_fill_pct=round(100*df[df.weekend].seats_booked.sum()/df[df.weekend].capacity.sum(),1),
 weekday_fill_pct=round(100*df[~df.weekend].seats_booked.sum()/df[~df.weekend].capacity.sum(),1),
 weakest_route=route.iloc[0].route,weakest_fill_pct=float(route.iloc[0].fill_pct),
 strongest_route=route.iloc[-1].route,strongest_fill_pct=float(route.iloc[-1].fill_pct),
 scenario_extra_seats=scenario_extra,scenario_incremental_revenue_inr=scenario_rev)
df.head(1000).to_csv(out/"simulated_departures_sample.csv",index=False)
route.to_csv(out/"route_fill_summary.csv",index=False)
df.groupby(["route","departure_slot"]).agg(departures=("route","size"),fill_pct=("fill_pct","mean"),
 empty=("empty_seats","sum")).round(1).reset_index().to_csv(out/"route_slot_fill.csv",index=False)
(out/"summary.json").write_text(json.dumps(summary,indent=2))
(out.parent/"FINDINGS.md").write_text(f"""# Findings (simulated data)

- {summary['departures']:,} simulated departures over 90 days on {summary['routes']} routes carried {summary['booked']:,} passengers against {summary['capacity']:,} seats: {summary['overall_fill_pct']}% fill and {summary['empty_seats']:,} empty seats.
- Weekend fill was {summary['weekend_fill_pct']}% versus {summary['weekday_fill_pct']}% on weekdays, so inventory and pricing actions should be set by day type, not as one network average.
- {summary['low_fill_departures']:,} departures ({summary['low_fill_share_pct']}%) ran below 55% fill. Weakest route: {summary['weakest_route']} at {summary['weakest_fill_pct']}%; strongest: {summary['strongest_route']} at {summary['strongest_fill_pct']}%.
- Revenue was Rs {summary['revenue_inr']:,} (Rs {summary['rev_per_avail_seat_inr']} per available seat), the metric that stops a high-fare but half-empty departure looking healthy.
- Scenario: a 10% fare nudge plus listing push on sub-55% departures, lifting fill by 9 percentage points, adds {summary['scenario_extra_seats']:,} seats and about Rs {summary['scenario_incremental_revenue_inr']:,} incremental revenue in the quarter.

Action for operations: review sub-55% departures 7 days and 48 hours before travel, nudge price or consolidate supply with the operator, and protect weekend inventory where fill already runs hot.
""")
print(json.dumps(summary,indent=2))
