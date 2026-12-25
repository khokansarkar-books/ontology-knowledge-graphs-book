"""Baseline: retrieve the top-k most similar documents for each question (TF-IDF cosine similarity,
standing in for an embedding model so the exercise runs offline)."""
import glob, json, os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
K = 3
docs = {os.path.basename(p)[:-4]: open(p, encoding="utf-8").read() for p in sorted(glob.glob("corpus/*.txt"))}
names, texts = list(docs), list(docs.values())
vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(texts)
D = vec.transform(texts)
def retrieve(q, k=K):
    s = cosine_similarity(vec.transform([q]), D)[0]
    top = s.argsort()[::-1][:k]
    return [(names[i], round(float(s[i]), 3), texts[i]) for i in top]
if __name__ == "__main__":
    for q in json.load(open("eval-set.json")):
        print(q["id"], [(n, s) for n, s, _ in retrieve(q["question"])])
