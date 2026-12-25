import glob, time
from rdflib import Dataset
ds = Dataset(default_union=True)
ds.parse("northwind-demo.ttl", format="turtle")
ds.parse("extracted-graph.trig", format="trig")
print("triples:", len(list(ds.quads((None, None, None, None)))))
for f in sorted(glob.glob("cq/*.rq")):
    q = open(f).read(); t = time.perf_counter()
    rows = list(ds.query(q)); ms = (time.perf_counter() - t) * 1000
    print(f"\n== {f}  ({len(rows)} rows, {ms:.0f} ms)")
    for r in rows: print("  ", " | ".join("" if v is None else str(v) for v in r))
