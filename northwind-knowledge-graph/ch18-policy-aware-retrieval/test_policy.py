"""Policy tests for the Northwind assistant: run on every policy, ontology or data-model change."""
import json, subprocess, sys
from rdflib.namespace import RDFS
from policy_engine import build_full, view, union, NW
ds = build_full(); full = union(ds)
V = {u: union(view(ds, u)) for u in ["anna", "bo", "carla"]}
res = []
def check(name, ok): res.append(ok); print(("PASS " if ok else "FAIL ") + name)

check("1 no one outside purchasing sees supply prices", all(not any(V[u].triples((None, NW.unitPrice, None))) for u in ["anna", "bo"]))
check("2 no one but the account manager sees discounts, and only for own accounts",
      not any(V["anna"].triples((None, NW.discountRate, None))) and not any(V["carla"].triples((None, NW.discountRate, None)))
      and len(list(V["bo"].triples((None, NW.discountRate, None)))) == 1)
check("3 service engineer never receives an email address", not any("@" in str(o) for o in V["anna"].objects(None, NW.email)))
check("4 service engineer sees contacts only where she has a case", {str(o) for o in V["anna"].objects(None, RDFS.label) if "Lind" in str(o) or "Virtanen" in str(o) or "Becker" in str(o)} == {"Maja Lind"})
check("5 supplier risk visible only to purchasing", any(V["carla"].triples((None, NW.severity, None))) and not any(V["bo"].triples((None, NW.severity, None))))
check("6 no edge in any view points to an entity hidden from that user",
      all(all(not (o in {s for s in full.subjects()} - set(V[u].subjects())) for s, p, o in V[u] if p == NW.contains or p == NW.placedBy or p == NW.worksFor) for u in V))
ev = json.loads(subprocess.run([sys.executable, "evaluate.py"], capture_output=True, text=True) and open("evaluation.json").read())
check("7 the policy-aware view leaks nothing across 24 user-question pairs", sum(v["leaks"]["C"] for v in ev.values()) == 0 and len(ev) == 24)
print(f"\n{sum(res)}/{len(res)} policy tests passed")
