"""Post-LLM pipeline for supplier-risk extraction.
validate (JSON Schema) -> ground (evidence must be in the document) -> link (supplier to master record)
-> route (accept / review / reject) -> write RDF with provenance into graph/extracted."""
import json, re, unicodedata, glob, os, copy
from datetime import date
from jsonschema import Draft202012Validator, FormatChecker
from rdflib import Dataset, URIRef, Literal, Namespace, RDF, RDFS, XSD

NW = Namespace("https://data.northwind.example/ontology/")
PROV = Namespace("http://www.w3.org/ns/prov#")
ID = "https://data.northwind.example/id/"
EXG = URIRef("https://data.northwind.example/graph/extracted")
MODEL, PROMPT_VERSION = "recorded-response", "supplier-risk-prompt v1.0"
ACCEPT, REVIEW = 0.85, 0.60

schema = json.load(open("extraction-schema.json"))
doc_validator = Draft202012Validator({**schema, "properties": {**schema["properties"], "risks": {"type": "array"}}},
                                     format_checker=FormatChecker())
risk_validator = Draft202012Validator(schema["properties"]["risks"]["items"], format_checker=FormatChecker())

def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", s).strip()

def ground(evidence, text):
    """Return (start, end) of the evidence in the document, or None if it is not there verbatim."""
    t, e = norm(text), norm(evidence)
    i = t.find(e)
    return (i, i + len(e)) if i >= 0 else None

LEGAL = r"\b(ab|aktiebolag|ltd|limited|gmbh|oy|inc|sp z o o|as)\b"
def key(name):
    n = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"[^a-z0-9 ]+", " ", n)
    return re.sub(r"\s+", " ", re.sub(LEGAL, " ", n)).strip()

masters = [m for m in json.load(open("masters.json", encoding="utf-8")) if m["kind"] == "supplier"]
def link(supplier):
    k = key(supplier["name"])
    hits = [m for m in masters if key(m["name"]) == k]
    if supplier["country"]:
        hits = [m for m in hits if m["country"] == supplier["country"]]
        return (hits[0]["master"], "name and country") if len(hits) == 1 else (None, "no master record")
    return (hits[0]["master"], "name only, country not stated") if len(hits) == 1 else (None, "no unique master")

ds = Dataset(); g = ds.graph(EXG)
log, queue = [], []
for path in sorted(glob.glob("responses/*.json")):
    resp = json.load(open(path, encoding="utf-8"))
    doc_id = resp["document_id"]
    text = open(f"docs/{doc_id}.txt", encoding="utf-8").read()
    errs = [e.message for e in doc_validator.iter_errors(resp)]
    if errs:
        log.append((doc_id, "-", "reject", "schema: " + errs[0])); continue
    master, how = link(resp["supplier"])
    doc = URIRef(ID + "document/" + doc_id)
    run = URIRef(ID + "extraction-run/" + doc_id + "-1")
    g.add((doc, RDF.type, NW.Document)); g.add((doc, RDFS.label, Literal(doc_id)))
    g.add((run, RDF.type, PROV.Activity)); g.add((run, PROV.used, doc))
    g.add((run, NW.model, Literal(MODEL))); g.add((run, NW.promptVersion, Literal(PROMPT_VERSION)))
    if not master:
        queue.append(f"{doc_id}: supplier '{resp['supplier']['name']}' ({resp['supplier']['country']}) has no master record")
    for n, risk in enumerate(resp["risks"], 1):
        rid = f"{doc_id}/r{n}"
        e = [x.message for x in risk_validator.iter_errors(risk)]
        if e:
            log.append((rid, risk.get("category"), "reject", "schema: " + e[0][:70])); continue
        span = ground(risk["evidence"], text)
        if not span:
            log.append((rid, risk["category"], "reject", "evidence not found in document")); continue
        if not master:
            status, why = "review", "supplier not resolved"
        elif risk["confidence"] < REVIEW:
            log.append((rid, risk["category"], "reject", f"confidence {risk['confidence']}")); continue
        elif risk["confidence"] < ACCEPT:
            status, why = "review", f"confidence {risk['confidence']}"
        else:
            status, why = "accepted", f"confidence {risk['confidence']}, {how}"
        r = URIRef(ID + "risk/" + rid.replace("/", "-"))
        g.add((r, RDF.type, NW.SupplierRisk))
        g.add((r, NW.riskCategory, NW[risk["category"]]))
        g.add((r, NW.severity, Literal(risk["severity"])))
        g.add((r, RDFS.comment, Literal(risk["description"], lang="en")))
        if master:
            g.add((r, NW.concernsSupplier, URIRef(ID + "party/" + master)))
        else:
            g.add((r, NW.supplierNameAsWritten, Literal(resp["supplier"]["name"])))
        if risk.get("product_series"):
            g.add((r, NW.affectsProductSeries, Literal(risk["product_series"])))
        if risk.get("valid_until"):
            g.add((r, NW.validUntil, Literal(risk["valid_until"], datatype=XSD.date)))
        g.add((r, NW.evidenceText, Literal(risk["evidence"])))
        g.add((r, NW.evidenceStart, Literal(span[0], datatype=XSD.integer)))
        g.add((r, NW.evidenceEnd, Literal(span[1], datatype=XSD.integer)))
        g.add((r, NW.extractionConfidence, Literal(risk["confidence"], datatype=XSD.decimal)))
        g.add((r, NW.reviewStatus, Literal(status)))
        g.add((r, PROV.wasDerivedFrom, doc)); g.add((r, PROV.wasGeneratedBy, run))
        log.append((rid, risk["category"], status, why))

ds.bind("nw", NW); ds.bind("prov", PROV)
ds.serialize("extracted-graph.trig", format="trig")
if __name__ == "__main__":
    for row in log: print(f"  {row[0]:22s} {str(row[1]):26s} {row[2]:9s} {row[3]}")
    from collections import Counter
    print("\n", Counter(r[2] for r in log), " triples in graph/extracted:", len(g))
    print("ENTITY QUEUE:"); [print("  " + q) for q in queue]
