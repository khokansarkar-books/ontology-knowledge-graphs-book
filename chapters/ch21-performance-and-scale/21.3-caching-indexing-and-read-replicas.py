# Chapter 21 — Performance and scale — listing from Section 21.3, as printed in the book.
class CachedStore:
    def query(self, q):
        key = (self.version, q)
        if key in self.cache:
            return self.cache[key]          # hit: microseconds
        res = list(self.store.query(q))
        self.cache[key] = res
        return res

    def update(self, u):
        self.store.update(u)
        self.version += 1                   # any write invalidates every answer
        self.cache.clear()
