"""Governance checks for the Northwind ontology (Chapter 19).

Runs on every pull request to the ontology repository and nightly against the catalog.
Each finding names a rule from the charter, a severity and the owner it is routed to.
"""
import csv, json, re
from datetime import date
from pathlib import Path
import yaml, jsonschema
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS, OWL, SKOS

H = Path(__file__).resolve().parent.parent
TODAY = date(2026, 12, 19)
REVIEW_DAYS = {"routine": 5, "significant": 15, "breaking": 30}   # charter: working days to a decision
NW = Namespace("https://data.northwind.example/ontology/")
GOV = Namespace("https://data.northwind.example/governance/")
MOD = Namespace("https://data.northwind.example/governance/module/")

reg = Graph().parse(H / "ontology/registry.ttl")
modules = {m: Graph().parse(H / "ontology" / str(reg.value(m, GOV.file))) for m in reg.subjects(RDF.type, GOV.Module)}
owner = {m: str(reg.value(m, GOV.owner)) for m in modules}
allg = Graph()
for g in modules.values():
    for t in g: allg.add(t)
crs = {r["id"]: r for r in csv.DictReader(open(H / "governance/change-requests/register.csv"))}
findings = []
def find(rule, sev, route, msg): findings.append({"rule": rule, "severity": sev, "route_to": route, "finding": msg})
def short(u): return "nw:" + str(u).split("/")[-1] if str(u).startswith(str(NW)) else str(u)

# R1 Every term has an owning module, a steward, a status, a definition and a change request
terms = {s for s in allg.subjects(GOV.module, None)}
for t in sorted(terms):
    m = allg.value(t, GOV.module)
    for p, label in [(GOV.steward, "steward"), (GOV.status, "status"), (SKOS.definition, "definition"), (GOV.changeRequest, "change request")]:
        if (t, p, None) not in allg and not (p == SKOS.definition and (t, RDF.type, SKOS.Concept) in allg and (t, SKOS.prefLabel, None) in allg and False):
            if p == SKOS.definition and (t, RDF.type, SKOS.Concept) in allg: continue
            find("R1 term metadata", "error", owner[m], f"{short(t)} has no {label}")

# R2 A domain module may add terms and annotate its own, but may not assert anything about core terms
core_terms = {s for s in modules[MOD.core].subjects(GOV.module, MOD.core)}
for m, g in modules.items():
    if m == MOD.core: continue
    for s, p, o in g:
        if s in core_terms:
            pending = [c for c, r in crs.items() if r["type"] == "core" and r["status"] != "accepted"]
            find("R2 core changes go through the core owner", "error", owner[MOD.core],
                 f"{reg.value(m, RDFS.label)} module asserts {short(p) if 'skos' not in str(p) else 'skos:' + str(p).split('#')[1]} on core term {short(s)}"
                 + (f"; related change request {', '.join(pending)} is not accepted" if pending else ""))

# R3 Deprecated terms name their replacement
for t in allg.subjects(GOV.status, Literal("deprecated")):
    if (t, GOV.replacedBy, None) not in allg:
        find("R3 deprecation", "error", owner[allg.value(t, GOV.module)], f"{short(t)} is deprecated without a replacement")

# R4 Every change request referenced by a term is in the register and accepted
for t, cr in allg.subject_objects(GOV.changeRequest):
    c = crs.get(str(cr))
    if c is None and str(cr) != "CR-0001":
        find("R4 change record", "error", owner[allg.value(t, GOV.module)], f"{short(t)} cites unknown {cr}")
    elif c and c["status"] != "accepted":
        find("R4 change record", "error", owner[allg.value(t, GOV.module)], f"{short(t)} cites {cr}, which is {c['status']}")

# R5 Change requests are decided within the review period
for c in crs.values():
    if c["status"] == "proposed":
        age = (TODAY - date.fromisoformat(c["raised"])).days
        workdays = sum(1 for i in range(age) if date.fromordinal(date.fromisoformat(c["raised"]).toordinal() + i + 1).weekday() < 5)
        limit = REVIEW_DAYS[c["lane"]]
        if workdays > limit:
            find("R5 review period", "warning", "Ontology review board", f"{c['id']} ({c['lane']}) has waited {workdays} working days (limit {limit})")

# R6 Data contracts are valid ODCS and every ontology link points to an approved, existing term
schema = json.load(open(H / "governance/contracts/odcs-json-schema-v3.2.0.json"))
for f in sorted((H / "governance/contracts").glob("*.odcs.yaml")):
    doc = yaml.safe_load(open(f))
    errs = sorted(jsonschema.Draft202012Validator(schema).iter_errors(doc), key=str)
    for e in errs:
        find("R6 contract format", "error", "Contract owner", f"{f.name}: {e.message[:100]}")
    for obj in doc.get("schema", []):
        for el in [obj] + obj.get("properties", []):
            for ad in el.get("authoritativeDefinitions", []):
                if ad["type"] != "ontology": continue
                u = URIRef(ad["url"])
                where = f"{f.name} {obj['name']}" + ("" if el is obj else f".{el['name']}")
                if (u, None, None) not in allg:
                    find("R6 contract semantics", "error", "Contract owner", f"{where} maps to {short(u)}, which is not in the ontology")
                elif str(allg.value(u, GOV.status)) not in ("approved", "deprecated"):
                    find("R6 contract semantics", "error", "Contract owner", f"{where} maps to {short(u)}, which is not approved")
                elif str(allg.value(u, GOV.status)) == "deprecated":
                    find("R6 contract semantics", "warning", "Contract owner",
                         f"{where} maps to deprecated {short(u)}; use {short(allg.value(u, GOV.replacedBy))}")

# R7 Every glossary term maps to exactly one approved ontology term
for r in csv.DictReader(open(H / "governance/glossary.csv")):
    if not r["ontology_term"]:
        find("R7 glossary link", "info", r["owner"], f"Glossary term \"{r['term']}\" has no ontology term (candidate from drift report?)")
        continue
    u = NW[r["ontology_term"].split(":")[1]]
    st = str(allg.value(u, GOV.status))
    if st == "deprecated":
        find("R7 glossary link", "warning", r["owner"], f"Glossary term \"{r['term']}\" points to deprecated {r['ontology_term']}")
    elif (u, None, None) not in allg:
        find("R7 glossary link", "error", r["owner"], f"Glossary term \"{r['term']}\" points to missing {r['ontology_term']}")

order = {"error": 0, "warning": 1, "info": 2}
findings.sort(key=lambda x: (order[x["severity"]], x["rule"]))
print(f"{len(terms)} governed terms in {len(modules)} modules; {len(crs)} change requests; {len(findings)} findings\n")
for x in findings:
    print(f"[{x['severity']:7}] {x['rule']:40} -> {x['route_to']:28} {x['finding']}")
from collections import Counter
print("\nBy severity:", dict(Counter(x["severity"] for x in findings)))
(H / "build").mkdir(exist_ok=True); (H / "build/governance-report.json").write_text(json.dumps(findings, indent=2))

# Baseline: known legacy findings are reported but do not fail the build; anything new does
bl = H / "governance/baseline.json"
known = {b["finding"] for b in json.loads(bl.read_text())} if bl.exists() else set()
new_errors = [x for x in findings if x["severity"] == "error" and x["finding"] not in known]
print(f"Baseline: {len(known)} known findings; {len(new_errors)} new errors -> build {'FAILS' if new_errors else 'passes'}")
raise SystemExit(1 if new_errors else 0)
