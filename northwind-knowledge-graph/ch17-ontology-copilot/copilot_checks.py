"""Automated checks on the co-pilot's proposal (Chapter 17).

Runs six checks on every proposed term and writes check-report.json:
  grounding   the evidence quote appears in the cited source
  style       naming, label, definition length, circular definitions, parent/domain/range exist
  duplicate   similarity to an existing term of the same kind (TF-IDF over label + definition)
  code-list   three or more new subclasses of a new class without properties (house style: use SKOS)
  purpose     the term serves at least one competency question
  alignment   the reuse target exists in the real vocabulary and is the same kind of term
"""
import json, re, difflib
from pathlib import Path
from rdflib import Graph, URIRef, RDF, RDFS, OWL
from rdflib.namespace import SKOS
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

HERE = Path(__file__).parent
NW = "https://data.northwind.example/ontology/"
NS = {"nw": NW, "gist": "https://w3id.org/semanticarts/ns/ontology/gist/", "schema": "https://schema.org/",
      "owl": str(OWL), "xsd": "http://www.w3.org/2001/XMLSchema#", "skos": str(SKOS)}
DUP_THRESHOLD = 0.18   # recall-oriented screen; calibrate on your own past review decisions

def iri(curie): p, _, l = curie.partition(":"); return URIRef(NS[p] + l)
def norm(s): return re.sub(r"\s+", " ", s).strip().lower()

core = Graph().parse(HERE / "northwind-core-v0.4.ttl")
sources = {p.stem: p.read_text() for p in (HERE / "sources").iterdir()}
vocab = Graph()
vocab.parse(HERE / "vocab/gistCore.ttl"); vocab.parse(HERE / "vocab/schemaorg.ttl")
terms = json.loads((HERE / "proposal.json").read_text())["terms"]
proposed = {t["iri"] for t in terms}

def kind_of(g, u):
    types = set(g.objects(u, RDF.type))
    if types & {OWL.Class, RDFS.Class}: return "Class"
    if types & {OWL.ObjectProperty, OWL.DatatypeProperty, RDF.Property}: return "Property"
    return None

# existing terms for duplicate search
existing = []
for s in set(core.subjects(RDFS.label, None)):
    k = kind_of(core, s)
    if k:
        text = " ".join([str(core.value(s, RDFS.label))] + [str(a) for a in core.objects(s, SKOS.altLabel)]
                        + [str(core.value(s, SKOS.definition) or "")])
        existing.append((s, k, text))
docs = [e[2] for e in existing] + [f'{t["label"]} {t["definition"]}' for t in terms]
vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True).fit(docs)
E = vec.transform([e[2] for e in existing])

def exists(curie):
    if curie.startswith(("xsd:", "owl:")): return True
    return curie in proposed or any(core.triples((iri(curie), None, None)))

report = []
for t in terms:
    tk = "Class" if t["kind"] == "Class" else "Property"
    flags = []
    # grounding
    for ev in t["evidence"]:
        src = sources.get(ev["doc"])
        if src is None or norm(ev["quote"]) not in norm(src):
            flags.append(("grounding", f'Quote not found in {ev["doc"]}: "{ev["quote"][:60]}"'))
    # style
    local = t["iri"].split(":")[1]
    if "_" in local or (tk == "Class" and not local[0].isupper()) or (tk == "Property" and not local[0].islower()):
        flags.append(("style", f"Name {t['iri']} breaks the naming convention"))
    if len(t["definition"].split()) < 8:
        flags.append(("style", "Definition shorter than 8 words"))
    if norm(t["label"]) in norm(t["definition"]):
        flags.append(("style", f'Circular definition: repeats "{t["label"]}"'))
    for key in ("parent", "domain", "range"):
        if t.get(key) and not exists(t[key]):
            flags.append(("style", f"{key} {t[key]} does not exist"))
    # duplicates
    v = vec.transform([f'{t["label"]} {t["definition"]}'])
    sims = cosine_similarity(v, E)[0]
    best = sorted(((sims[i], existing[i][0]) for i in range(len(existing)) if existing[i][1] == tk
                   and str(existing[i][0]) != NW + t.get("parent", "x:").split(":")[1]), reverse=True)[:2]
    hits = [f"nw:{str(u).split('/')[-1]} ({x:.2f})" for x, u in best if x >= DUP_THRESHOLD]
    if hits:
        flags.append(("duplicate", "Similar to existing " + ", ".join(hits)))
    # code list modelled as subclasses
    if tk == "Class":
        subs = [x for x in terms if x.get("parent") == t["iri"]]
        if len(subs) >= 3 and not any(x.get("domain") in [s["iri"] for s in subs] for x in terms):
            flags.append(("code-list", f"{len(subs)} subclasses with no properties of their own; house style uses a SKOS concept scheme"))
    # purpose
    if not t["answers_cq"]:
        flags.append(("purpose", "Serves no competency question"))
    # alignment
    for a in t["alignments"]:
        u = iri(a["target"])
        if not any(vocab.triples((u, None, None))):
            local_t = a["target"].split(":")[1]
            names = {str(s).split("/")[-1] for s in vocab.subjects(RDF.type, RDFS.Class)} | \
                    {str(s).split("/")[-1] for s in vocab.subjects(RDF.type, OWL.Class)}
            near = difflib.get_close_matches(local_t, names, n=2, cutoff=0.6)
            flags.append(("alignment", f'{a["target"]} does not exist in the vocabulary; nearest: {", ".join(near) or "none"}'))
        elif kind_of(vocab, u) and kind_of(vocab, u) != tk:
            flags.append(("alignment", f'{a["target"]} is a {kind_of(vocab, u).lower()}, but {t["iri"]} is a {tk.lower()}'))
    report.append({"iri": t["iri"], "kind": t["kind"], "flags": [{"check": c, "message": m} for c, m in flags]})

(HERE / "check-report.json").write_text(json.dumps(report, indent=2))
clean = [r for r in report if not r["flags"]]
print(f"{len(report)} proposed terms; {len(clean)} pass every check; {len(report) - len(clean)} flagged\n")
for r in report:
    print(f'{r["iri"]:28} ' + ("ok" if not r["flags"] else "; ".join(f'[{f["check"]}] {f["message"]}' for f in r["flags"])))
from collections import Counter
print("\nFlags by check:", dict(Counter(f["check"] for r in report for f in r["flags"])))
