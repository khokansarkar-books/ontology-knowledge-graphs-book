"""Semantic diff between two versions of the Northwind ontology, with a release-impact classification.

Compares the merged ontology modules (not the files), so reformatting or moving a triple between
modules is not a change. Each difference is classified:
  major  removes a term, or changes what existing data or queries may rely on (domain, range,
         superclass, property kind, a SHACL constraint that becomes stricter)
  minor  adds terms or optional structure
  patch  labels, definitions, alternative labels, governance metadata
It also enforces the deprecation policy and lists consumers that use changed terms.
"""
import re, subprocess
from pathlib import Path
from rdflib import Graph, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SKOS

ROOT = Path(__file__).resolve().parent.parent
GOV = "https://data.northwind.example/governance/"
SH = "http://www.w3.org/ns/shacl#"
MODULES = ["core.ttl", "service.ttl", "supply.ttl"]
STRUCTURAL = {RDFS.domain, RDFS.range, RDFS.subClassOf, RDFS.subPropertyOf, OWL.inverseOf, OWL.disjointWith, OWL.equivalentClass}
KINDS = {OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, SKOS.Concept, SKOS.ConceptScheme, OWL.AnnotationProperty}

def load(ref=None):
    g = Graph()
    for m in MODULES:
        if ref:
            text = subprocess.run(["git", "show", f"{ref}:ontology/{m}"], cwd=ROOT, capture_output=True, text=True).stdout
            if text: g.parse(data=text, format="turtle")
        elif (ROOT / "ontology" / m).exists():
            g.parse(ROOT / "ontology" / m)
    return g

def shapes(ref=None):
    g = Graph()
    if ref:
        text = subprocess.run(["git", "show", f"{ref}:shapes/service-shapes.ttl"], cwd=ROOT, capture_output=True, text=True).stdout
        g.parse(data=text, format="turtle")
    else:
        g.parse(ROOT / "shapes/service-shapes.ttl")
    return g

def terms(g):
    return {s for s, o in g.subject_objects(RDF.type) if o in KINDS and isinstance(s, URIRef)}

def short(u):
    s = str(u)
    for p, ns in [("nw:", "https://data.northwind.example/ontology/"), ("gov:", GOV), ("skos:", str(SKOS)), ("rdfs:", str(RDFS)), ("owl:", str(OWL))]:
        if s.startswith(ns): return p + s[len(ns):]
    return s

def vt(v): return tuple(int(x) for x in v.split("."))

def diff(old_ref, new_version):
    old, new = load(old_ref), load()
    changes = []
    ot, nt = terms(old), terms(new)
    for t in sorted(ot - nt):
        rf = old.value(t, URIRef(GOV + "removableFrom"))
        changes.append(("major", "removed term", short(t)))
        if rf is not None and vt(new_version) < vt(str(rf)):
            changes.append(("policy", "deprecation policy", f"{short(t)} may not be removed before {rf} (release is {new_version})"))
        elif rf is None:
            changes.append(("policy", "deprecation policy", f"{short(t)} was removed without first being deprecated"))
    for t in sorted(nt - ot):
        changes.append(("minor", "added term", short(t)))
    for t in sorted(ot & nt):
        for s, p, o in old.triples((t, None, None)):
            if (s, p, o) not in new:
                if p in STRUCTURAL or (p == RDF.type and o in KINDS):
                    changes.append(("major", "changed structure", f"{short(t)} no longer {short(p)} {short(o)}"))
                else:
                    changes.append(("patch", "changed annotation", f"{short(t)} {short(p)}: removed \"{o}\""))
        for s, p, o in new.triples((t, None, None)):
            if (s, p, o) not in old:
                if p in STRUCTURAL:
                    changes.append(("major", "changed structure", f"{short(t)} now {short(p)} {short(o)}"))
                elif p == OWL.deprecated or p == URIRef(GOV + "status") and str(o) == "deprecated":
                    changes.append(("minor", "deprecated term", short(t)))
                else:
                    changes.append(("patch", "changed annotation", f"{short(t)} {short(p)}: added \"{o}\""))
    # SHACL: a constraint that becomes stricter is breaking for existing data
    os_, ns_ = shapes(old_ref), shapes()
    for p in ["minCount", "maxCount", "in", "datatype", "class"]:
        P = URIRef(SH + p)
        if len(set(ns_.subject_objects(P))) > len(set(os_.subject_objects(P))):
            changes.append(("major", "stricter shape", f"new sh:{p} constraint"))
    return changes

def required_bump(changes):
    kinds = {c[0] for c in changes}
    return "major" if "major" in kinds else "minor" if "minor" in kinds else "patch" if "patch" in kinds else "none"

def declared_bump(old, new):
    o, n = vt(old), vt(new)
    if o[0] < 1:   # pre-1.0: minor acts as major, patch as minor (SemVer item 4 leaves 0.x open; this is our policy)
        return "major" if n[1] > o[1] else "minor" if n[2] > o[2] else "none"
    return "major" if n[0] > o[0] else "minor" if n[1] > o[1] else "patch" if n[2] > o[2] else "none"

def consumers_of(changed_terms):
    """Contracts, CQ queries, mappings and glossary entries that use a changed term."""
    hits = []
    files = list((ROOT / "cq").glob("*.rq")) + list((ROOT / "governance/contracts").glob("*.yaml")) + [ROOT / "governance/glossary.csv"]
    for f in files:
        text = f.read_text()
        for t in changed_terms:
            local = t.split(":")[1]
            if re.search(rf"(nw:|ontology/){re.escape(local)}\b", text):
                hits.append((f.relative_to(ROOT).as_posix(), t))
    return hits
