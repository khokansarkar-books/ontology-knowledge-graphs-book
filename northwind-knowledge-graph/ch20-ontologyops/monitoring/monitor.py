"""Daily monitoring for the Northwind graph (Chapter 20): freshness, quality and usage."""
import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from rdflib import Graph, Namespace, Literal
from pyshacl import validate

ROOT = Path(__file__).resolve().parent.parent
NOW = datetime(2026, 12, 19, 11, 0)
GOV = Namespace("https://data.northwind.example/governance/")

print("Freshness (now 2026-12-19 11:00 UTC)")
for r in csv.DictReader(open(ROOT / "monitoring/load-log.csv")):
    age = (NOW - datetime.fromisoformat(r["last_load_utc"])).total_seconds() / 3600
    state = "OK" if age <= float(r["freshness_sla_hours"]) else "STALE"
    print(f"  {r['graph']:18} {age:6.1f} h old, limit {r['freshness_sla_hours']:>3} h  {state}")

data = Graph()
for f in ["ontology/core.ttl", "ontology/service.ttl", "data/northwind-demo.ttl", "data/service-data.ttl"]:
    data.parse(ROOT / f)
conforms, rg, _ = validate(data, shacl_graph=Graph().parse(ROOT / "shapes/service-shapes.ttl"))
print(f"\nQuality: SHACL on the service graph conforms = {conforms}")

onto = Graph()
for m in ["core", "service", "supply"]:
    onto.parse(ROOT / "ontology" / f"{m}.ttl")
deprecated = {"nw:" + str(s).split("/")[-1] for s in onto.subjects(GOV.status, Literal("deprecated"))}
governed = {"nw:" + str(s).split("/")[-1] for s in onto.subjects(GOV.module, None)}
use = defaultdict(set); count = defaultdict(int)
rows = [l for l in open(ROOT / "monitoring/query-log.csv") if not l.startswith("#")]
for r in csv.DictReader(rows):
    for t in r["terms"].split():
        use[t].add(r["consumer"]); count[t] += 1
print("\nUsage of deprecated terms (blocks removal until zero)")
for t in sorted(deprecated):
    print(f"  {t}: {count[t]} queries by {', '.join(sorted(use[t])) or 'no one'}")
unused = sorted(governed - set(use))
print(f"\nGoverned terms not used by any consumer in the log: {len(unused)} of {len(governed)}")
print("  e.g. " + ", ".join(unused[:6]))
