"""Monthly cost model for three Northwind graph deployments (Chapter 21).

List prices, US East (N. Virginia). Checked December 2026 against the AWS Neptune pricing page and
two secondary sources (see PRICES notes). Prices change: re-check before you use these numbers.
"""
HOURS = 730
PRICES = {
    "r6g_large_hr": 0.3287,      # db.r6g.large on-demand, Standard storage (secondary source, checked Oct 2026)
    "ncu_hr": 0.1608,            # Neptune Serverless, per NCU-hour, Standard (secondary source, checked Oct 2026)
    "storage_gb_mo": 0.10,       # Standard storage (AWS pricing page example)
    "io_per_million": 0.20,      # Standard I/O (AWS pricing page example)
    "backup_gb_mo": 0.021,       # backup beyond the free allowance (AWS pricing page example)
    "analytics_mncu_hr": 0.03,   # Neptune Analytics, 16 m-NCU = $0.48/h in N. Virginia (secondary source, Feb 2026)
}
P = PRICES
WORKLOAD = {"store_gb": 60, "io_millions": 900, "backup_gb": 120}   # Northwind at ~50 M triples, assumed

def storage(w):
    return w["store_gb"] * P["storage_gb_mo"] + w["io_millions"] * P["io_per_million"] + w["backup_gb"] * P["backup_gb_mo"]

def a_provisioned(w):   # writer + 1 reader in a second AZ, always on
    return {"compute": 2 * P["r6g_large_hr"] * HOURS, "storage+I/O": storage(w)}

def b_serverless(w):    # writer + reader; 8 NCU for 10 business hours on 22 days, 1 NCU otherwise
    busy = 22 * 10; idle = HOURS - busy
    ncu_hours = 2 * (8 * busy + 1 * idle)
    return {"compute": ncu_hours * P["ncu_hr"], "storage+I/O": storage(w)}

def c_with_analytics(w):  # scenario B plus a 64 m-NCU analytics graph for 2 h every night
    base = b_serverless(w)
    base["analytics"] = 64 * P["analytics_mncu_hr"] * 2 * 30
    return base

def d_dr_region(w):       # scenario A plus a secondary region with one reader (global database)
    base = a_provisioned(w)
    base["DR region"] = P["r6g_large_hr"] * HOURS + w["store_gb"] * P["storage_gb_mo"]
    return base

if __name__ == "__main__":
    import json
    out = {}
    for name, f in [("A Provisioned, 2 instances", a_provisioned), ("B Serverless, 2 instances", b_serverless),
                    ("C Serverless + nightly analytics", c_with_analytics), ("D Provisioned + DR region", d_dr_region)]:
        parts = {k: round(v, 0) for k, v in f(WORKLOAD).items()}
        out[name] = parts
        print(f"{name:36} ${sum(parts.values()):>7,.0f}/month  {parts}")
    json.dump(out, open("cost-results.json", "w"), indent=2)
