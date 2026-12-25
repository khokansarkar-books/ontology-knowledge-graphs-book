"""Project the RDF graph into a property graph and run graph algorithms with NetworkX."""
import networkx as nx
from rdflib import Graph, Namespace, RDF, RDFS
from networkx.algorithms.community import louvain_communities
NW = Namespace("https://data.northwind.example/ontology/")
g = Graph().parse("northwind-demo.ttl")
lab = lambda n: str(g.value(n, RDFS.label) or str(n).rsplit("/", 1)[-1])
D = nx.DiGraph()
for role, _, comp in g.triples((None, NW.supplies, None)):          # supplier -> component
    org = g.value(role, NW.playedBy); D.add_edge(lab(org), lab(comp), type="SUPPLIES")
for c, _, whole in g.triples((None, NW.partOf, None)):             # component -> assembly or pump
    D.add_edge(lab(c), lab(whole), type="PART_OF")
for pump, _, role in g.triples((None, NW.ownedBy, None)):          # pump -> customer
    D.add_edge(lab(pump), lab(g.value(role, NW.playedBy)), type="OWNED_BY")
pumps = {lab(p) for p in g.subjects(RDF.type, NW.Pump)}
customers = {lab(g.value(r, NW.playedBy)) for r in g.subjects(RDF.type, NW.Customer)}
suppliers = {lab(g.value(r, NW.playedBy)) for r in g.subjects(RDF.type, NW.Supplier)}
for n in D.nodes:
    D.nodes[n]["kind"] = ("supplier" if n in suppliers else "customer" if n in customers
                          else "pump" if n in pumps else "component")
print("nodes", D.number_of_nodes(), "edges", D.number_of_edges())

# 1. Supplier reach: how many customers depend on each supplier (directed reachability)
print("\nSupplier reach (customers downstream):")
reach = {}
for s in [n for n, k in D.nodes(data="kind") if k == "supplier"]:
    cust = sorted(n for n in nx.descendants(D, s) if D.nodes[n]["kind"] == "customer")
    reach[s] = cust; print(f"  {s:28s} {len(cust)}  {cust}")

# 2. Betweenness centrality on the undirected projection
U = D.to_undirected()
bc = nx.betweenness_centrality(U, normalized=True)
print("\nTop betweenness:")
for n, v in sorted(bc.items(), key=lambda x: -x[1])[:5]: print(f"  {n:28s} {v:.3f}")

# 3. Communities (Louvain, fixed seed for repeatability)
comms = louvain_communities(U, seed=42)
print("\nCommunities:")
for i, c in enumerate(sorted(comms, key=len, reverse=True), 1): print(f"  {i}: {sorted(c)}")

# 4. Shortest path
p = nx.shortest_path(U, "Tarnow Precision Sp. z o.o.", "Nordic Water Oy")
print("\nShortest path Tarnow -> Nordic Water:", " -> ".join(p))
