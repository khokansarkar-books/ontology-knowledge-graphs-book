"""Incremental SHACL validation (Chapter 21).

Full validation re-checks every node. After a change, only the changed subjects (and nodes whose
shapes look at them) need checking. pySHACL's focus_nodes argument limits validation to a list of nodes.
"""
import random, time
from rdflib import Graph, Namespace, Literal, RDF, URIRef, XSD
from pyshacl import validate

NW = Namespace("https://data.northwind.example/ontology/")
ID = "https://data.northwind.example/id/"
SHAPES = """
@prefix sh: <http://www.w3.org/ns/shacl#> . @prefix nw: <https://data.northwind.example/ontology/> .
@prefix nws: <https://data.northwind.example/shapes/> . @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
nws:PumpShape a sh:NodeShape ; sh:targetClass nw:Pump ;
  sh:property [ sh:path nw:serialNumber ; sh:minCount 1 ; sh:maxCount 1 ; sh:pattern "^NW-[0-9]{7}$" ] ;
  sh:property [ sh:path nw:ownedBy ; sh:minCount 1 ; sh:class nw:Customer ] ;
  sh:property [ sh:path nw:ratedFlow ; sh:datatype xsd:decimal ; sh:minExclusive 0 ] .
"""

def build(pumps, seed=3):
    rnd = random.Random(seed); g = Graph()
    for c in range(pumps // 50):
        g.add((URIRef(f"{ID}cust/{c}"), RDF.type, NW.Customer))
    for p in range(pumps):
        a = URIRef(f"{ID}asset/{p}")
        g.add((a, RDF.type, NW.Pump)); g.add((a, NW.serialNumber, Literal(f"NW-{p:07d}")))
        g.add((a, NW.ownedBy, URIRef(f"{ID}cust/{rnd.randrange(pumps // 50)}")))
        g.add((a, NW.ratedFlow, Literal(f"{rnd.uniform(5, 400):.1f}", datatype=XSD.decimal)))
    return g

shapes = Graph().parse(data=SHAPES, format="turtle")
for pumps in (5000, 20000):
    g = build(pumps)
    t = time.perf_counter(); ok, _, _ = validate(g, shacl_graph=shapes); full = time.perf_counter() - t
    # A day's change batch: 50 pumps edited, two of them badly
    changed = [URIRef(f"{ID}asset/{k}") for k in range(0, pumps, pumps // 50)][:50]
    g.set((changed[7], NW.serialNumber, Literal("NW-12AB")))
    g.set((changed[21], NW.ratedFlow, Literal("-3", datatype=XSD.decimal)))
    t = time.perf_counter(); ok_f, rg_f, _ = validate(g, shacl_graph=shapes); full2 = time.perf_counter() - t
    t = time.perf_counter(); ok_i, rg_i, _ = validate(g, shacl_graph=shapes, focus_nodes=changed, inplace=True); inc = time.perf_counter() - t
    nf = len(list(rg_f.subjects(RDF.type, URIRef("http://www.w3.org/ns/shacl#ValidationResult"))))
    ni = len(list(rg_i.subjects(RDF.type, URIRef("http://www.w3.org/ns/shacl#ValidationResult"))))
    print(f"{pumps:,} pumps ({len(g):,} triples): clean full {full:.2f} s | after change: full {full2:.2f} s, {nf} results | "
          f"incremental (50 focus nodes) {inc:.3f} s, {ni} results | speed-up {full2/inc:.0f}x")
