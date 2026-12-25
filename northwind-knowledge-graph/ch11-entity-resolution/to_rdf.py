"""Write the resolution result as RDF into the identity named graph."""
import json, csv
from rdflib import Dataset, Graph, URIRef, Literal, Namespace, RDF, RDFS, XSD
NW = Namespace("https://data.northwind.example/ontology/")
ID = "https://data.northwind.example/id/"
IDG = URIRef("https://data.northwind.example/graph/identity")

def src_iri(rid):
    return URIRef(ID + "org/" + rid.replace("erp-v-", "erp-v").replace("crm-", "crm-"))

golden = json.load(open("golden.json", encoding="utf-8"))
decisions = json.load(open("decisions.json"))
steward = {frozenset((d["a"], d["b"])): d for d in csv.DictReader(open("steward-decisions.csv"))}
best = {}
for d in decisions:
    if d["verdict"] == "match":
        for r in (d["a"], d["b"]):
            if d["p"] >= best.get(r, (0, ""))[0]:
                best[r] = (d["p"], d["method"])

ds = Dataset(); g = ds.graph(IDG)
for gr in golden:
    m = URIRef(ID + "party/" + gr["master"])
    g.add((m, RDF.type, NW.Organisation)); g.add((m, RDF.type, NW.MasterRecord))
    g.add((m, RDFS.label, Literal(gr["name"], lang="en")))
    g.add((m, NW.countryCode, Literal(gr["country"])))
    if gr["vat"]: g.add((m, NW.vatNumber, Literal(gr["vat"])))
    if gr["domain"]: g.add((m, NW.webDomain, Literal(gr["domain"])))
    for rid in gr["members"]:
        s = src_iri(rid)
        g.add((s, NW.resolvedTo, m))
        link = URIRef(ID + "identity-link/" + rid)
        g.add((link, RDF.type, NW.IdentityLink))
        g.add((link, NW.sourceRecord, s)); g.add((link, NW.master, m))
        st = next((d for k, d in steward.items() if rid in k and d["decision"] == "same"), None)
        if st:
            g.add((link, NW.method, Literal("steward decision"))); g.add((link, NW.decidedBy, Literal(st["steward"])))
        elif rid in best:
            p, how = best[rid]
            g.add((link, NW.method, Literal(how.split(" (")[0]))); g.add((link, NW.confidence, Literal(p, datatype=XSD.decimal)))
        else:
            g.add((link, NW.method, Literal("singleton: no candidate matched")))
ds.bind("nw", NW)
ds.serialize("identity-graph.trig", format="trig")
print("identity graph triples:", len(g))
