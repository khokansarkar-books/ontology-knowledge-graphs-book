"""Compare three retrieval strategies for each user and question (Chapter 18).

A  no policy: query the whole graph.
B  post-filter: query the whole graph, then drop result rows that mention an entity the user may not see.
C  policy-aware view: query only the user's view (policy_engine.view).
A leak is a result row returned by A or B that the user's view does not support (not in C's result)."""
import json
from pathlib import Path
from rdflib import URIRef, Literal
from policy_engine import build_full, view, union, PREFIXES

H = Path(__file__).parent
USERS = ["anna", "bo", "carla"]
ds = build_full()
full = union(ds)
qs = {p.stem: p.read_text() for p in sorted((H / "questions").glob("*.rq"))}

def short(v):
    s = str(v)
    return s.split("/")[-1] if isinstance(v, URIRef) else s

def run(g, q):
    return {tuple(short(x) for x in r) for r in g.query(q, initNs=PREFIXES)}

results, totals = {}, {"A": 0, "B": 0, "C": 0}
for u in USERS:
    vu = union(view(ds, u))
    visible = {s for s in vu.subjects()} | {o for o in vu.objects() if isinstance(o, URIRef)}
    hidden = ({s for s in full.subjects()} - visible)
    for name, q in qs.items():
        a = run(full, q)
        c = run(vu, q)
        raw = list(full.query(q, initNs=PREFIXES))
        b = {tuple(short(x) for x in r) for r in raw if not any(isinstance(x, URIRef) and x in hidden for x in r)}
        leaks = {"A": len(a - c), "B": len(b - c), "C": 0}
        for k in totals: totals[k] += leaks[k]
        results[f"{u}/{name}"] = {"A": sorted(a), "B": sorted(b), "C": sorted(c), "leaks": leaks}
        print(f"{u:6} {name:36} A {len(a)} rows, {leaks['A']} leaked | B {len(b)} rows, {leaks['B']} leaked | C {sorted(c)}")
    print()
print("Total leaked rows:", totals)
(H / "evaluation.json").write_text(json.dumps(results, indent=2))
