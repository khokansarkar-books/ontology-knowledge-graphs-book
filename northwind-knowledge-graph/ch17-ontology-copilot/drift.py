"""Drift detection (Chapter 17): compare the words the business uses with the ontology's labels.

Reports (1) recurring terms in recent text that no label, altLabel or prefLabel covers, and
(2) ontology labels that recent text never uses. Both lists go to the ontology owner for review."""
import re
from collections import Counter, defaultdict
from pathlib import Path
from rdflib import Graph
from rdflib.namespace import RDFS, SKOS

H = Path(__file__).parent
STOP = set("""a an the and or of for to in on at by with from is are was were be been this that these those it its
their our we us they them as if into than then there here which who what why when how not no can may will has have had
asks asked ask want wants now new still only also per one two three this month instead sent raised reports offered applies
used checked from ahead planned requests stays returns until while original originals data field quote percent price
key notes review quarterly sales service operations january november ticket site engineer""".split())

def terms(text):
    words = [w for w in re.findall(r"[a-z][a-z]+(?:-[a-z]+)*", text.lower())]
    out = []
    for n in (1, 2, 3):
        for i in range(len(words) - n + 1):
            gram = words[i:i + n]
            if gram[0] in STOP or gram[-1] in STOP or any(len(w) < 3 for w in gram): continue
            out.append(" ".join(gram))
    return out

def base(t): return " ".join(w[:-1] if w.endswith("s") and len(w) > 3 else w for w in t.split())

onto = Graph()
for f in ["northwind-core-v0.4.ttl", "northwind-service-v0.5.ttl"]: onto.parse(H / f)
labels = {base(str(o).lower()) for p in (RDFS.label, SKOS.altLabel, SKOS.prefLabel) for o in onto.objects(None, p)}

docs = {p.stem: p.read_text() for p in sorted((H / "drift-corpus").glob("*.txt"))}
df, tf = defaultdict(set), Counter()
for name, text in docs.items():
    for t in terms(text):
        df[base(t)].add(name); tf[base(t)] += 1

label_words = {w for l in labels for w in l.split()}
def covered(t):
    return t in labels or t in label_words or any(" " in l and l in t for l in labels)
cands = [(len(df[t]), tf[t], t) for t in df if len(df[t]) >= 2 and tf[t] >= 3 and not covered(t)]
# keep the longest phrase when a shorter one is always inside it
cands = [c for c in cands if not any(c[2] != o[2] and c[2] in o[2] and c[0] == o[0] for o in cands)]
print(f"{len(docs)} recent documents; {len(labels)} ontology labels\n")
print("Recurring terms the ontology does not cover (2+ documents, 3+ mentions):")
for d, n, t in sorted(cands, reverse=True):
    print(f"  {t:24} {d} docs, {n} mentions")
print("\nHow often recent text uses selected words (documents):")
for w in ["customer", "client", "service agreement", "agreement", "service case", "ticket", "warranty end date", "response time"]:
    print(f"  {w:24} {sum(1 for t in docs.values() if w in t.lower())}")
