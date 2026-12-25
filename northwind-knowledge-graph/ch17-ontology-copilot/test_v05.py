"""Tests the reviewed v0.5 extension: CQ-11..13 on sample data, SHACL on sample data,
and consistency between review decisions and the published ontology."""
import csv, json
from pathlib import Path
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import XSD, RDF, OWL, SKOS
from pyshacl import validate

H = Path(__file__).parent
NW = "https://data.northwind.example/ontology/"
g = Graph()
for f in ["northwind-demo.ttl", "northwind-core-v0.4.ttl", "northwind-service-v0.5.ttl", "service-data.ttl"]:
    g.parse(H / f)
def short(x):
    s = str(x)
    for p, ns in [("asset:", "/id/asset/"), ("case:", "/id/case/")]:
        if ns in s: return p + s.split(ns)[1]
    return s
bind = {"today": Literal("2026-12-19", datatype=XSD.date), "now": Literal("2026-12-18T18:00:00", datatype=XSD.dateTime)}
expected = json.loads((H / "cq-expected.json").read_text())
ok = 0
for name in ["cq-11", "cq-12", "cq-13"]:
    rows = [[short(v) for v in r] for r in g.query((H / "cq" / f"{name}.rq").read_text(), initBindings=bind)]
    passed = rows == expected[name]; ok += passed
    print(f"{'PASS' if passed else 'FAIL'}  {name}: {rows}")

conforms, _, text = validate(g, shacl_graph=Graph().parse(H / "service-shapes.ttl"))
ok += conforms; print(f"{'PASS' if conforms else 'FAIL'}  SHACL on sample service data")

v05 = Graph().parse(H / "northwind-service-v0.5.ttl")
defined = {str(s).replace(NW, "nw:") for s in v05.subjects(RDF.type, None)}
problems = []
for d in csv.DictReader(open(H / "review-decisions.csv")):
    if d["decision"] in ("accept", "edit") and d["final"] not in defined:
        problems.append(f'{d["final"]} accepted but not in v0.5')
    if d["decision"] == "reject" and d["proposed"] in defined:
        problems.append(f'{d["proposed"]} rejected but present in v0.5')
undef = [s for s in v05.subjects(RDF.type, None) if (s, SKOS.definition, None) not in v05]
problems += [f"{s} has no definition" for s in undef]
ok += not problems
print(f"{'PASS' if not problems else 'FAIL'}  decisions match the published v0.5 {problems or ''}")
print(f"\n{ok}/5 checks passed")
