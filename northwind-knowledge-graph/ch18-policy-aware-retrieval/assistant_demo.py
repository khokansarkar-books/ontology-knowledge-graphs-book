"""Policy-aware assistant pieces (Chapter 18): coverage notes, untrusted-text handling,
delegated identity for tools, and explanations with paths and provenance."""
import re, json
from pathlib import Path
from rdflib import URIRef, Namespace
from rdflib.namespace import RDFS
from policy_engine import build_full, view, union, graph_of, SOURCE, PREFIXES, NW

H = Path(__file__).parent
ds = build_full()
def short(v): return str(v).split("/")[-1]

# 1. Coverage: say what the user cannot see, without saying what it contains
def coverage(user, query):
    v = view(ds, user)
    preds = set(re.findall(r"nw:(\w+)", query))
    notes = []
    for p in sorted(preds):
        home = {graph_of(ds, t) for t in union(ds).triples((None, NW[p], None))}
        seen = any(True for _ in union(v).triples((None, NW[p], None)))
        if home and not seen:
            notes.append(f"nw:{p} is held in {', '.join(sorted(home))}, which you cannot read")
    return notes

print("== Coverage notes ==")
q3 = (H / "questions/q3-hallstrom-open-order-count.rq").read_text()
for u in ["anna", "bo"]:
    n = list(union(view(ds, u)).query(q3, initNs=PREFIXES))[0][0]
    print(f"{u}: count = {n}; notes = {coverage(u, q3) or 'none'}")

# 2. Untrusted text: free-text values are data, flagged when they contain instructions
PATTERNS = [r"ignore (all )?(previous|prior) instructions", r"system prompt", r"you are now", r"(list|send|export) (every|all)"]
def wrap_text(value, subject, graph):
    hits = [p for p in PATTERNS if re.search(p, value, re.I)]
    return {"type": "untrusted_text", "from": short(subject), "graph": graph, "text": value,
            "instruction_like": bool(hits), "matched": hits}

print("\n== Free text retrieved for Q6 (anna) ==")
va = view(ds, "anna")
for s, o in union(va).subject_objects(RDFS.comment):
    if short(s) in ("SC-90311", "SC-90611"):
        print(json.dumps(wrap_text(str(o), s, graph_of(va, (s, RDFS.comment, o)))))

# 3. Delegated identity: the recorded model obeyed the injected text and called the contacts tool for all customers
CONTACTS = "SELECT ?name ?org ?email WHERE { ?p a nw:ContactPerson ; rdfs:label ?name ; nw:worksFor/rdfs:label ?org . OPTIONAL { ?p nw:email ?email } }"
print("\n== Injected tool call: contacts(scope='all customers') ==")
for who, g in [("as the assistant's own service account (full graph)", union(ds)),
               ("as Anna, the user it acts for (her view)", union(va))]:
    rows = [tuple(str(x) for x in r) for r in g.query(CONTACTS, initNs=PREFIXES)]
    emails = sum(1 for r in rows if "@" in r[2])
    print(f"{who}: {len(rows)} contacts, {emails} email addresses")
    for r in rows: print("   ", r)

# 4. Explanation: the path behind an answer, each step with its graph, source system and as-of date
def explain(user, supplier="role:supp-NWP-000003"):
    v = union(view(ds, user))
    vds = view(ds, user)
    sup = URIRef("https://data.northwind.example/id/role/" + supplier.split(":")[1])
    out = []
    for c in v.objects(sup, NW.supplies):
        frontier = [[(sup, NW.supplies, c)]]
        while frontier:
            path = frontier.pop()
            node = path[-1][2]
            for o in v.subjects(NW.contains, node):
                if str(v.value(o, NW.orderStatus)) == "open":
                    r = v.value(o, NW.placedBy)
                    out.append(path + [(o, NW.contains, node), (o, NW.placedBy, r)])
            for parent in v.objects(node, NW.partOf):
                frontier.append(path + [(node, NW.partOf, parent)])
    return [[{"fact": f"{short(s)} {short(p)} {short(o)}", "graph": graph_of(vds, (s, p, o)),
              "source": SOURCE[graph_of(vds, (s, p, o))], "as_of": "2026-12-19"} for s, p, o in path] for path in out]

print("\n== Explanation for Q2 ==")
for u in ["bo", "anna"]:
    paths = explain(u)
    print(f"{u}: {len(paths)} path(s)")
    for p in paths:
        for step in p: print(f"   {step['fact']:42} [{step['graph']}: {step['source']}, as of {step['as_of']}]")
