"""Benchmark a synthetic Northwind graph at several sizes (Chapter 21).

Generates a Northwind-shaped graph (suppliers, a four-level bill of materials, pump series, installed pumps,
customers, orders), loads it into Oxigraph (an embedded RDF store written in Rust), and times five query
patterns. It also measures the cost and benefit of materialising the transitive partOf closure.

Usage: python bench.py 20000 200000 1000000
"""
import json, os, random, shutil, statistics, sys, time
from pathlib import Path
import pyoxigraph as ox

NW = "https://data.northwind.example/ontology/"
ID = "https://data.northwind.example/id/"
H = Path(__file__).parent
def n(p): return ox.NamedNode(NW + p)
def i(p): return ox.NamedNode(ID + p)
TYPE = ox.NamedNode("http://www.w3.org/1999/02/22-rdf-syntax-ns#type")
LIT = ox.Literal

def generate(pumps, seed=7):
    """Yield quads. Sizes scale with the number of installed pumps."""
    rnd = random.Random(seed)
    series = max(20, pumps // 500)          # pump series (product types)
    assemblies = series * 4                  # assembly types
    components = assemblies * 5              # component types
    subparts = components                    # sub-components
    suppliers = max(50, pumps // 2000)
    customers = max(100, pumps // 50)
    orders = pumps // 4
    g = ox.DefaultGraph()
    for s in range(suppliers):
        yield ox.Quad(i(f"supp/{s}"), TYPE, n("Supplier"), g)
    for p in range(subparts):
        yield ox.Quad(i(f"sub/{p}"), TYPE, n("Component"), g)
        yield ox.Quad(i(f"supp/{rnd.randrange(suppliers)}"), n("supplies"), i(f"sub/{p}"), g)
        yield ox.Quad(i(f"sub/{p}"), n("partOf"), i(f"comp/{rnd.randrange(components)}"), g)
    for c in range(components):
        yield ox.Quad(i(f"comp/{c}"), TYPE, n("Component"), g)
        yield ox.Quad(i(f"supp/{rnd.randrange(suppliers)}"), n("supplies"), i(f"comp/{c}"), g)
        yield ox.Quad(i(f"comp/{c}"), n("partOf"), i(f"asm/{c // 5}"), g)
        if rnd.random() < 0.2:   # shared components appear in a second assembly
            yield ox.Quad(i(f"comp/{c}"), n("partOf"), i(f"asm/{rnd.randrange(assemblies)}"), g)
    for a in range(assemblies):
        yield ox.Quad(i(f"asm/{a}"), TYPE, n("Assembly"), g)
        yield ox.Quad(i(f"asm/{a}"), n("partOf"), i(f"series/{a // 4}"), g)
    for s in range(series):
        yield ox.Quad(i(f"series/{s}"), TYPE, n("PumpSeries"), g)
    for c in range(customers):
        yield ox.Quad(i(f"cust/{c}"), TYPE, n("Customer"), g)
        yield ox.Quad(i(f"cust/{c}"), n("label"), LIT(f"Customer {c}"), g)
    for p in range(pumps):
        a = i(f"asset/{p}")
        yield ox.Quad(a, TYPE, n("Pump"), g)
        yield ox.Quad(a, n("ofSeries"), i(f"series/{rnd.randrange(series)}"), g)
        yield ox.Quad(a, n("ownedBy"), i(f"cust/{rnd.randrange(customers)}"), g)
        yield ox.Quad(a, n("serialNumber"), LIT(f"NW-{p:07d}"), g)
    for o in range(orders):
        ordn = i(f"ord/{o}")
        yield ox.Quad(ordn, TYPE, n("Order"), g)
        yield ox.Quad(ordn, n("placedBy"), i(f"cust/{rnd.randrange(customers)}"), g)
        yield ox.Quad(ordn, n("contains"), i(f"series/{rnd.randrange(series)}"), g)
        yield ox.Quad(ordn, n("orderStatus"), LIT("open" if rnd.random() < 0.15 else "closed"), g)

P = "PREFIX nw: <https://data.northwind.example/ontology/> PREFIX id: <https://data.northwind.example/id/> "
QUERIES = {
    "Q1 lookup: one pump's owner": P + "SELECT ?c WHERE { id:asset\\/12345 nw:ownedBy ?c }",
    "Q2 two hops: one customer's pumps and series": P + "SELECT ?a ?s WHERE { ?a nw:ownedBy id:cust\\/42 ; nw:ofSeries ?s }",
    "Q3 exposure via partOf+ (rewrite)": P + """SELECT (COUNT(DISTINCT ?cust) AS ?n) WHERE {
        id:supp\\/3 nw:supplies ?part . ?part nw:partOf+ ?s . ?s a nw:PumpSeries .
        ?o nw:contains ?s ; nw:orderStatus "open" ; nw:placedBy ?cust }""",
    "Q4 exposure via materialised closure": P + """SELECT (COUNT(DISTINCT ?cust) AS ?n) WHERE {
        id:supp\\/3 nw:supplies ?part . ?part nw:partOfClosure ?s . ?s a nw:PumpSeries .
        ?o nw:contains ?s ; nw:orderStatus "open" ; nw:placedBy ?cust }""",
    "Q5 aggregate: open orders per customer, top 10": P + """SELECT ?cust (COUNT(?o) AS ?n) WHERE {
        ?o nw:placedBy ?cust ; nw:orderStatus "open" } GROUP BY ?cust ORDER BY DESC(?n) LIMIT 10""",
}

def materialise(store):
    t = time.perf_counter()
    store.update(P + "INSERT { ?x nw:partOfClosure ?y } WHERE { ?x nw:partOf+ ?y }")
    return time.perf_counter() - t

def timed(store, q, runs=5):
    out = []
    for _ in range(runs):
        t = time.perf_counter(); res = list(store.query(q)); out.append((time.perf_counter() - t) * 1000)
    return out, res

def dir_mb(p):
    return sum(f.stat().st_size for f in Path(p).rglob("*") if f.is_file()) / 1e6

def run(pumps):
    path = H / f"store-{pumps}"
    shutil.rmtree(path, ignore_errors=True)
    store = ox.Store(str(path))
    t = time.perf_counter(); store.bulk_extend(generate(pumps)); store.flush(); load = time.perf_counter() - t
    triples = len(store)
    mat_s = materialise(store); store.flush()
    closure = len(store) - triples
    res = {"pumps": pumps, "triples": triples, "load_s": round(load, 1), "store_mb": round(dir_mb(path), 1),
           "materialise_s": round(mat_s, 2), "closure_triples": closure, "queries": {}}
    answers = {}
    for name, q in QUERIES.items():
        ms, r = timed(store, q)
        answers[name] = [str(x[0]) for x in r][:1]
        res["queries"][name] = {"first_ms": round(ms[0], 2), "median_ms": round(statistics.median(ms[1:]), 2)}
    res["q3_equals_q4"] = answers["Q3 exposure via partOf+ (rewrite)"] == answers["Q4 exposure via materialised closure"]
    res["exposed_customers"] = answers["Q3 exposure via partOf+ (rewrite)"]
    del store; shutil.rmtree(path, ignore_errors=True)
    return res

if __name__ == "__main__":
    results = [run(int(a)) for a in sys.argv[1:]]
    (H / "results.json").write_text(json.dumps(results, indent=2))
    for r in results:
        print(f"\n{r['pumps']:,} pumps: {r['triples']:,} triples, load {r['load_s']} s, {r['store_mb']} MB; "
              f"closure +{r['closure_triples']:,} triples in {r['materialise_s']} s; Q3==Q4 {r['q3_equals_q4']} ({r['exposed_customers']})")
        for q, v in r["queries"].items():
            print(f"   {q:48} first {v['first_ms']:>9} ms   median {v['median_ms']:>9} ms")
