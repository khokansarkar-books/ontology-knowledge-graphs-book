"""Graph side of the assistant: entity linking, a catalogue of named query tools,
an ontology-based query check for generated SPARQL, and verbalised graph context."""
import re, difflib
from rdflib import Dataset, Graph, Namespace, RDF, RDFS, URIRef
from rdflib.plugins.sparql import prepareQuery
NW = "https://data.northwind.example/ontology/"
PFX = """PREFIX nw: <https://data.northwind.example/ontology/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX prov: <http://www.w3.org/ns/prov#>
"""
TODAY = "2026-12-18"
ds = Dataset(default_union=True)
ds.parse("northwind-demo.ttl", format="turtle")
ds.parse("extracted-graph.trig", format="trig")
vocab = Graph().parse("northwind-vocabulary-v0.3.ttl")
VOCAB = {str(s) for s in vocab.subjects() if str(s).startswith(NW)}

# ---------- entity linking: mention -> IRI using labels in the graph ----------
COUNTRIES = {"germany": "DE", "sweden": "SE", "finland": "FI", "united kingdom": "GB", "poland": "PL"}
def norm(s): return set(re.findall(r"[a-z0-9]+(?:-[0-9]+)?", s.lower()))
LABELS = [(str(s), str(o)) for s, o in ds.subject_objects(RDFS.label)
          if "/party/" in str(s) or "/part/" in str(s)]
def link(mention):
    if mention.lower() in COUNTRIES: return COUNTRIES[mention.lower()], mention
    m = norm(mention)
    best = max(LABELS, key=lambda sl: (len(m & norm(sl[1])) / len(m | norm(sl[1])), -len(sl[1])))
    return best[0], best[1]

# ---------- named query tools (the Chapter 14 catalogue) ----------
TOOLS = {
 "customers_exposed_to_supplier": ("supplier", """SELECT DISTINCT ?customer WHERE {
   ?r nw:playedBy ?supplier ; nw:supplies ?c . ?c nw:partOf+ ?p .
   ?p a nw:Pump ; nw:ownedBy/nw:playedBy/rdfs:label ?customer . } ORDER BY ?customer"""),
 "active_customers_in_country": ("country", """SELECT ?customer WHERE {
   ?role a nw:Customer ; nw:playedBy ?o . ?o nw:countryCode ?country ; rdfs:label ?customer .
   FILTER EXISTS { ?ord nw:placedBy ?role ; nw:orderDate ?d ; nw:orderStatus ?s .
                   FILTER (?s != "cancelled" && ?d >= "2025-12-18"^^xsd:date) } }"""),
 "backup_suppliers_for_component": ("component", """SELECT ?alternative ?expires ?sharedParentWithPrimary WHERE {
   ?alt nw:sourcingRole "approved alternative" ; nw:governsSupplyOf ?component ; nw:validTo ?expires ;
        nw:withSupplier/nw:playedBy ?a . ?a rdfs:label ?alternative .
   ?pri nw:sourcingRole "primary" ; nw:governsSupplyOf ?component ; nw:withSupplier/nw:playedBy ?p .
   OPTIONAL { ?a nw:subsidiaryOf ?par . ?p nw:subsidiaryOf ?par . ?par rdfs:label ?sharedParentWithPrimary } }"""),
 "open_orders_exposed_to_supplier_risks": ("supplier", """SELECT DISTINCT ?order ?risk ?source WHERE {
   ?r a nw:SupplierRisk ; nw:reviewStatus "accepted" ; nw:concernsSupplier ?supplier ;
      nw:riskCategory ?cat ; nw:affectsProductSeries ?series ; prov:wasDerivedFrom/rdfs:label ?source .
   ?pump nw:productSeries ?series . ?o nw:contains ?pump ; nw:orderStatus "open" .
   BIND (STRAFTER(STR(?o), "/order/") AS ?order) BIND (STRAFTER(STR(?cat), "ontology/") AS ?risk) }"""),
 "service_cases_for_component": ("component", """SELECT ?case ?pump ?opened WHERE {
   ?sc a nw:ServiceCase ; nw:about ?p ; nw:openedOn ?opened . ?component nw:partOf+ ?p .
   FILTER (?opened >= "2026-09-19"^^xsd:date)
   BIND (STRAFTER(STR(?sc), "/case/") AS ?case) BIND (STRAFTER(STR(?p), "/asset/") AS ?pump) } ORDER BY ?opened"""),
}
def run_tool(name, value):
    var, body = TOOLS[name]
    term = f'"{value}"' if not value.startswith("http") else f"<{value}>"
    q = PFX + body.replace("SELECT", f"SELECT", 1)
    q = q.replace("WHERE {", f"WHERE {{ VALUES ?{var} {{ {term} }}", 1)   # bind the parameter as a value, never by string-splicing user text
    return [[None if v is None else str(v) for v in r] for r in ds.query(q)], list(ds.query(q).vars)

# ---------- ontology-based query check (OBQC) for generated SPARQL ----------
def obqc(sparql):
    """Every nw: term in the query must exist in the ontology vocabulary."""
    prepareQuery(sparql)                                   # raises on syntax errors
    used = set(re.findall(r"nw:([A-Za-z_]+)", sparql))
    errors = []
    for t in sorted(used):
        if NW + t not in VOCAB:
            near = difflib.get_close_matches(t, [v[len(NW):] for v in VOCAB], n=3, cutoff=0.5)
            errors.append(f"nw:{t} is not in the ontology" + (f"; did you mean {', '.join('nw:' + n for n in near)}?" if near else ""))
    return errors

def run_sparql(sparql):
    res = ds.query(sparql)
    return [[None if v is None else str(v) for v in r] for r in res], [str(v) for v in res.vars]

def verbalise(rows, cols, source):
    """Turn result rows into short, cited facts for the LLM's context."""
    if not rows: return [f"[{source}] no matching facts in the graph"]
    return [f"[{source}] " + "; ".join(f"{c}={v}" for c, v in zip(cols, r) if v is not None) for r in rows]
