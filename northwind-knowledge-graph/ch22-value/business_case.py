"""Five-year business case for the Northwind knowledge graph programme (Chapter 22).

Every input is an assumption a sponsor can challenge; each is named here. Change them and rerun.
Benefit from time saved comes from scorecard.json (hours saved per month on the 8 tracked questions)."""
import json
from pathlib import Path
H = Path(__file__).parent
sc = json.load(open(H / "scorecard.json"))

A = {
    "hours_saved_per_month": sc["time_to_answer"]["hours_saved_per_month"],  # measured on use case 1 (scorecard)
    "loaded_hourly_cost": 85,          # USD per analyst hour, from finance (assumed)
    "realisation": 0.5,                # share of saved hours that turn into value; the rest is absorbed (assumed)
    "ramp_months": (3, 9),             # benefits start in month 4, reach 100% in month 9
    # Later use cases reuse the same ontology, so each one is cheaper to deliver: (go-live month, monthly value, name)
    "later_use_cases": [(10, 9000, "supplier-risk agent: avoided expediting"),
                        (16, 6000, "policy-aware assistant: deflected tickets"),
                        (22, 12000, "warranty analytics: earlier batch recalls"),
                        (28, 15000, "regulatory reporting: fewer manual reconciliations")],
    "team_fte": {1: 2.0, 2: 2.0, 3: 2.0, 4: 2.0, 5: 2.0},   # ontologist + data engineer; product owner funded by the business
    "fte_cost_per_year": 150000,       # loaded, USD
    "platform_per_month": 915,         # Chapter 21 scenario D: provisioned + DR region
    "tools_per_year": 30000,           # modelling tools, CI, catalogue licences
    "one_off_setup": 40000,            # training, initial mapping, external review
    "discount_rate": 0.08,
}

def month_benefit(m):
    s, full = A["ramp_months"]
    ramp = 0 if m <= s else min(1, (m - s) / (full - s))
    b = ramp * A["hours_saved_per_month"] * A["loaded_hourly_cost"] * A["realisation"]
    for start, value, _ in A["later_use_cases"][:N_LATER]:
        if m >= start: b += value
    return b

def month_cost(m):
    y = (m - 1) // 12 + 1
    c = A["team_fte"][y] * A["fte_cost_per_year"] / 12 + A["platform_per_month"] + A["tools_per_year"] / 12
    return c + (A["one_off_setup"] if m == 1 else 0)

def run(n_later):
    global N_LATER; N_LATER = n_later
    rows, cum, npv = [], 0, 0
    for m in range(1, 61):
        b, c = month_benefit(m), month_cost(m)
        cum += b - c
        npv += (b - c) / (1 + A["discount_rate"]) ** (m / 12)
        rows.append({"month": m, "benefit": round(b), "cost": round(c), "cumulative": round(cum)})
    payback = next((r["month"] for r in rows if r["cumulative"] >= 0), None)
    low = min(rows, key=lambda r: r["cumulative"])
    years = {y: {"benefit": sum(r["benefit"] for r in rows[(y-1)*12:y*12]), "cost": sum(r["cost"] for r in rows[(y-1)*12:y*12])} for y in (1, 2, 3, 4, 5)}
    res = {"assumptions": A, "by_year": years, "npv_5y": round(npv), "payback_month": payback,
           "max_exposure": {"month": low["month"], "amount": low["cumulative"]}, "months": rows}
    for y, v in years.items():
        print(f"Year {y}: benefit ${v['benefit']:,.0f}  cost ${v['cost']:,.0f}  net ${v['benefit']-v['cost']:,.0f}")
    print(f"5-year NPV at {A['discount_rate']:.0%}: ${npv:,.0f} | payback month {payback} | max exposure ${-low['cumulative']:,.0f} in month {low['month']}")
    return res


out = {}
for name, n in [("single use case", 0), ("two use cases", 1), ("platform: five use cases", 4)]:
    print(f"\n== {name} ==")
    out[name] = run(n)
(H / "business-case.json").write_text(json.dumps(out, indent=2))
