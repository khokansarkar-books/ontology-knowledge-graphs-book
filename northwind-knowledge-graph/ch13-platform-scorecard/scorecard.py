"""Northwind graph platform scorecard: gates first, then weighted scores per workload.
Scores are 1-5 judgements for Northwind's requirements, not vendor rankings."""
import json
CRITERIA = ["Standards and semantics", "Reasoning and validation", "Traversal and graph analytics",
            "Scale and performance", "Security and governance", "Integration and virtualisation",
            "Operations and cost", "Skills and ecosystem"]
OPTIONS = ["A. Enterprise RDF store", "B. Managed dual-model cloud graph",
           "C. Native property-graph database", "D. Graph in the lakehouse or warehouse"]
SCORES = {  # rows = options, columns = criteria
 "A. Enterprise RDF store":               [5, 5, 2, 3, 4, 4, 3, 2],
 "B. Managed dual-model cloud graph":    [4, 2, 3, 4, 4, 3, 5, 3],
 "C. Native property-graph database":     [2, 2, 5, 4, 4, 3, 3, 5],
 "D. Graph in the lakehouse or warehouse":[2, 1, 3, 4, 5, 5, 4, 4],
}
WEIGHTS = {
 "Semantic core":     [25, 20, 5, 10, 15, 10, 10, 5],
 "Traversal serving": [5, 5, 25, 20, 15, 10, 10, 10],
}
GATES = {  # must-haves, pass/fail before scoring
 "Semantic core":     {"SPARQL 1.1 and native SHACL validation": {"A": 1, "B": 0, "C": 0, "D": 0},
                       "Named-graph or equivalent provenance": {"A": 1, "B": 1, "C": 0, "D": 0},
                       "Enterprise SSO and role-based access": {"A": 1, "B": 1, "C": 1, "D": 1}},
 "Traversal serving": {"Millisecond multi-hop traversal at Northwind scale": {"A": 1, "B": 1, "C": 1, "D": 1},
                       "Enterprise SSO and role-based access": {"A": 1, "B": 1, "C": 1, "D": 1}},
}
for w in WEIGHTS.values(): assert sum(w) == 100
def total(opt, wl):
    return sum(s * w for s, w in zip(SCORES[opt], WEIGHTS[wl])) / 100
out = {}
for wl in WEIGHTS:
    print(f"\n{wl}")
    rows = []
    for opt in OPTIONS:
        k = opt[0]
        passed = all(g[k] for g in GATES[wl].values())
        t = total(opt, wl)
        rows.append((opt, t, passed))
        print(f"  {opt:42s} {t:4.2f}  {'pass' if passed else 'FAIL gate'}")
    out[wl] = rows
# sensitivity: semantic core, move 10 points from standards to traversal
w = WEIGHTS["Semantic core"][:]; w[0] -= 10; w[2] += 10
print("\nSensitivity (semantic core, 10 points from standards to traversal):")
for opt in OPTIONS:
    print(f"  {opt:42s} {sum(s*x for s, x in zip(SCORES[opt], w))/100:4.2f}")
json.dump({"criteria": CRITERIA, "options": OPTIONS, "scores": SCORES, "weights": WEIGHTS}, open("scorecard.json", "w"), indent=1)
