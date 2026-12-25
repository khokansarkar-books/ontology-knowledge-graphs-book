"""Competency-question regression test: every CQ must return exactly its expected answer."""
import json, sys
from rdflib import Dataset
ds = Dataset(default_union=True); ds.parse("northwind-demo.ttl", format="turtle")
expected = json.load(open("cq-expected.json", encoding="utf-8"))
fails = 0
for cq, exp in expected.items():
    got = sorted(["" if v is None else str(v) for v in r] for r in ds.query(open(f"cq/{cq}.rq", encoding="utf-8").read()))
    ok = got == sorted(exp); fails += not ok
    print(f"{cq}: {'PASS' if ok else 'FAIL'}" + ("" if ok else f"\n  expected {sorted(exp)}\n  got      {got}"))
print(f"\n{len(expected) - fails}/{len(expected)} competency questions pass")
sys.exit(1 if fails else 0)
