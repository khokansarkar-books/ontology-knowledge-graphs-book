"""Apply a batch of change events to the graph by regenerating only the affected orders.
Pattern: subject-scoped replace. Every triple about an order (and its value node) is
owned by that order's source key, so we delete those subjects and map them again."""
import json, shutil, sqlite3, morph_kgc
from rdflib import Dataset, URIRef

ID = "https://data.northwind.example/id/order/"
ERP = URIRef("https://data.northwind.example/graph/erp")

def owned_subjects(key):
    return [URIRef(ID + key), URIRef(ID + key + "/value")]

def apply_to_source(db, events):
    con = sqlite3.connect(db)
    for e in events:
        if e["op"] == "u":
            sets = ", ".join(f"{k} = ?" for k in e["after"])
            con.execute(f"UPDATE {e['table']} SET {sets} WHERE VBELN = ?", [*e["after"].values(), e["key"]])
        elif e["op"] == "c":
            cols = ", ".join(e["after"]); qs = ", ".join("?" * len(e["after"]))
            con.execute(f"INSERT INTO {e['table']} ({cols}) VALUES ({qs})", list(e["after"].values()))
        elif e["op"] == "d":
            con.execute("DELETE FROM VBAP WHERE VBELN = ?", [e["key"]])
            con.execute("DELETE FROM VBAK WHERE VBELN = ?", [e["key"]])
    con.commit(); con.close()

def map_keys(db, keys):
    """Copy only the changed orders into a small delta database and run the same mapping on it."""
    shutil.copy(db, "delta.db")
    con = sqlite3.connect("delta.db"); marks = ",".join("?" * len(keys))
    for t in ("VBAK", "VBAP"):
        con.execute(f"DELETE FROM {t} WHERE VBELN NOT IN ({marks})", keys)
    con.execute("DELETE FROM KNA1"); con.commit(); con.close()
    cfg = ("[CONFIGURATION]\nlogging_level: ERROR\noutput_format: N-QUADS\n"
           "[ERP]\nmappings: northwind-erp.r2rml.ttl\ndb_url: sqlite:///delta.db\n")
    open("delta.ini", "w").write(cfg)
    return morph_kgc.materialize("delta.ini")

if __name__ == "__main__":
    events = json.load(open("changes.json"))
    ds = Dataset(); ds.parse("northwind-graph.trig", format="trig")
    before = len(list(ds.quads((None, None, None, None))))
    apply_to_source("erp.db", events)            # in production the source has already changed
    keys = sorted({e["key"] for e in events})
    erp = ds.graph(ERP)
    removed = 0
    for k in keys:
        for s in owned_subjects(k):
            for t in list(erp.triples((s, None, None))):
                erp.remove(t); removed += 1
    delta = map_keys("erp.db", keys)
    added = 0
    for s, p, o, c in delta.quads((None, None, None, None)):
        if (s, p, o) not in erp:
            erp.add((s, p, o)); added += 1
    after = len(list(ds.quads((None, None, None, None))))
    print(f"orders touched: {len(keys)}  triples removed: {removed}  added: {added}  total {before} -> {after}")
    ds.serialize("northwind-graph-after-cdc.trig", format="trig")
