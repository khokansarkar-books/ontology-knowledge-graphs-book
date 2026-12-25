"""A version-keyed query cache (Chapter 21). Cache key = (graph version, query text).
Any write bumps the version, so stale answers are never served; the cost is a cold cache after each load."""
import time, shutil
import pyoxigraph as ox
from bench import generate, QUERIES, H

class CachedStore:
    def __init__(self, store):
        self.store, self.version, self.cache, self.hits, self.misses = store, 0, {}, 0, 0
    def query(self, q):
        key = (self.version, q)
        if key in self.cache:
            self.hits += 1; return self.cache[key]
        self.misses += 1
        res = [tuple(str(v) for v in row) for row in self.store.query(q)]
        self.cache[key] = res; return res
    def update(self, u):
        self.store.update(u); self.version += 1; self.cache.clear()

path = H / "store-cache"; shutil.rmtree(path, ignore_errors=True)
s = ox.Store(str(path)); s.bulk_extend(generate(200000)); s.flush()
cs = CachedStore(s)
q = QUERIES["Q3 exposure via partOf+ (rewrite)"]
def t(f):
    a = time.perf_counter(); r = f(); return (time.perf_counter() - a) * 1000, r
print("miss  %.1f ms -> %s" % t(lambda: cs.query(q)))
print("hit   %.3f ms -> %s" % t(lambda: cs.query(q)))
cs.update('PREFIX nw: <https://data.northwind.example/ontology/> PREFIX id: <https://data.northwind.example/id/> '
          'INSERT DATA { id:ord\\/999999 a nw:Order ; nw:placedBy id:cust\\/77777 ; nw:contains id:series\\/0 ; nw:orderStatus "open" }')
print("after write (version %d): miss %.1f ms -> %s" % (cs.version, *t(lambda: cs.query(q))))
print("hits", cs.hits, "misses", cs.misses)
del s; shutil.rmtree(path, ignore_errors=True)
