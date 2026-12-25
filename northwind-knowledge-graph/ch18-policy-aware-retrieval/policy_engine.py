"""Policy-aware views over the Northwind graph (Chapter 18).

build_full()  loads the data into named graphs (core, sales, supply-commercial, service, personal, risk).
view(user)    returns only what that user may read: whole graphs, permitted rows, masked properties,
              and no edges that lead to hidden entities. Queries then run on the view, so filtering
              happens BEFORE retrieval, not after generation.
"""
from pathlib import Path
from rdflib import Dataset, Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS

H = Path(__file__).parent
NW = Namespace("https://data.northwind.example/ontology/")
G = Namespace("https://data.northwind.example/graph/")
USER = Namespace("https://data.northwind.example/id/user/")
SOURCE = {"core": "ERP master data and PLM bill of materials", "sales": "ERP sales",
          "supply-commercial": "ERP purchasing", "service": "FieldServ", "personal": "CRM contacts",
          "risk": "agent action log (Chapter 16)"}
PREFIXES = {"nw": NW, "rdfs": RDFS, "role": Namespace("https://data.northwind.example/id/role/"),
            "party": Namespace("https://data.northwind.example/id/party/"),
            "part": Namespace("https://data.northwind.example/id/part/"),
            "asset": Namespace("https://data.northwind.example/id/asset/")}

def build_full() -> Dataset:
    ds = Dataset()
    demo = Graph().parse(H / "northwind-demo.ttl")
    home = {NW.Order: "sales", NW.Agreement: "supply-commercial", NW.ServiceCase: "service"}
    for s, p, o in demo:
        t = demo.value(s, RDF.type)
        ds.graph(G[home.get(t, "core")]).add((s, p, o))
    ds.parse(H / "extra-data.trig", format="trig")
    return ds

def union(ds) -> Graph:
    u = Graph()
    for g in ds.graphs():
        for t in g: u.add(t)
    return u

def view(ds: Dataset, user: str) -> Dataset:
    pol = Graph().parse(H / "policy.ttl")
    u = USER[user]
    full = union(ds)
    out = Dataset()
    masks = set()
    for role in pol.objects(u, NW.hasRole):
        for g in pol.objects(role, NW.mayRead):
            for t in ds.graph(g): out.graph(g).add(t)
        for rule in pol.objects(role, NW.mayReadRows):
            g = pol.value(rule, NW.graph)
            where = str(pol.value(rule, NW.rowsWhere))
            rows = {r for (r,) in full.query(f"SELECT DISTINCT ?row WHERE {{ {where} }}",
                                             initNs=PREFIXES, initBindings={"user": u})}
            for s, p, o in ds.graph(g):
                if s in rows: out.graph(g).add((s, p, o))
        masks |= set(pol.objects(role, NW.masks))
    # property masking: the value is withheld, the fact that it exists is not
    for g in list(out.graphs()):
        for s, p, o in list(g):
            if p in masks:
                g.remove((s, p, o)); g.add((s, p, Literal("[withheld: not needed for this role]")))
    # no edges to hidden entities: an entity with facts in the full data but none in the view is hidden
    visible_subjects = {s for g in out.graphs() for s in g.subjects()}
    all_subjects = {s for g in ds.graphs() for s in g.subjects()}
    for g in list(out.graphs()):
        for s, p, o in list(g):
            if isinstance(o, URIRef) and p != RDF.type and o in all_subjects and o not in visible_subjects:
                g.remove((s, p, o))
    return out

def graph_of(ds, triple):
    for g in ds.graphs():
        if triple in g:
            return str(g.identifier).split("/")[-1]
    return None
