"""Northwind value scorecard (Chapter 22).

Computes the four metric families of 22.2 from artefacts built earlier in the book:
  reuse            ontology/ + monitoring/query-log.csv + the ODCS data contract (Chapters 19-20)
  time-to-answer   time-to-answer.csv (baseline from interviews, after = measured; see file header)
  quality defects  SHACL on data/ with shapes/ (Chapter 17) + governance-report.json (Chapter 19)
  AI accuracy      ai-evaluation.json: policy-correct answers per retrieval strategy (Chapter 18)
"""
import csv, json, re, statistics
from collections import defaultdict
from pathlib import Path
from rdflib import Graph, RDF, OWL, Namespace
from pyshacl import validate

H = Path(__file__).parent
NW = "https://data.northwind.example/ontology/"
out = {}

# ---- 1. Reuse -------------------------------------------------------------
onto = Graph()
for f in (H / "ontology").glob("*.ttl"):
    onto.parse(f)
terms = {str(s) for t in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
         for s in onto.subjects(RDF.type, t) if str(s).startswith(NW)}
users = defaultdict(set)
for row in csv.reader(l for l in open(H / "monitoring/query-log.csv") if not l.startswith("#")):
    if row[0] == "date": continue
    for t in row[2].split():
        users[NW + t.split(":")[1]].add(row[1])
contract = (H / "fieldserv-service-agreements.odcs.yaml").read_text()
for url in re.findall(r"url: (https://data\.northwind\.example/ontology/\S+)", contract):
    users[url].add("contract:fieldserv")
used = {t for t in terms if users[t]}
shared = {t for t in terms if len(users[t]) >= 2}
consumers = set().union(*users.values())
out["reuse"] = {"governed_terms": len(terms), "terms_used": len(used), "terms_used_by_2plus": len(shared),
                "reuse_rate": round(len(shared) / len(used), 2), "consumers": len(consumers),
                "most_reused": sorted(((len(users[t]), t.split("/")[-1]) for t in shared), reverse=True)[:5]}

# ---- 2. Time to answer ----------------------------------------------------
rows = list(csv.DictReader(l for l in open(H / "time-to-answer.csv") if not l.startswith("#")))
before = [float(r["before_hours"]) for r in rows]; after = [float(r["after_minutes"]) / 60 for r in rows]
out["time_to_answer"] = {"questions": len(rows), "median_before_hours": statistics.median(before),
                         "median_after_minutes": round(statistics.median(after) * 60, 1),
                         "hours_saved_per_month": round(sum((b - a) * float(r["asked_per_month"])
                                                            for b, a, r in zip(before, after, rows)), 1)}

# ---- 3. Data-quality defects ------------------------------------------------
data = Graph(); [data.parse(f) for f in (H / "data").glob("*.ttl")]
shapes = Graph(); [shapes.parse(f) for f in (H / "shapes").glob("*.ttl")]
ok, rg, _ = validate(data, shacl_graph=shapes, ont_graph=onto, inference="rdfs")
SH = Namespace("http://www.w3.org/ns/shacl#")
viol = list(rg.subjects(RDF.type, SH.ValidationResult))
focus = {rg.value(v, SH.focusNode) for v in viol}
entities = {s for s, _, o in data.triples((None, RDF.type, None)) if str(o).startswith(NW)}
gov = json.load(open(H / "governance-report.json"))
out["quality"] = {"data_entities": len(entities), "shacl_violations": len(viol), "entities_with_defects": len(focus),
                  "defects_per_100_entities": round(100 * len(focus) / len(entities), 1),
                  "ontology_governance_errors": sum(1 for g in gov if g["severity"] == "error")}

# ---- 4. AI answer accuracy ------------------------------------------------
ev = json.load(open(H / "ai-evaluation.json"))
acc = {k: sum(1 for r in ev.values() if sorted(map(tuple, r[k])) == sorted(map(tuple, r["C"]))) for k in "ABC"}
out["ai_accuracy"] = {"cases": len(ev), **{f"strategy_{k}_policy_correct": f"{v}/{len(ev)}" for k, v in acc.items()},
                      "leaked_rows": {k: sum(r["leaks"][k] for r in ev.values()) for k in "ABC"}}

(H / "scorecard.json").write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
