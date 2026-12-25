"""Entity resolution for Northwind customers and suppliers.
Steps: standardise -> block -> deterministic rules -> probabilistic score -> cluster -> golden record -> RDF."""
import csv, json, math, re, unicodedata, itertools, os
from collections import defaultdict
import jellyfish

COUNTRY = {"sweden": "SE", "finland": "FI", "germany": "DE", "united kingdom": "GB", "norway": "NO"}
LEGAL = {"ab": "AB", "aktiebolag": "AB", "oy": "OY", "gmbh": "GMBH", "gmbh co kg": "GMBH_CO_KG",
         "ltd": "LTD", "limited": "LTD", "inc": "INC", "as": "AS"}
ABBREV = {"ind": "industrial", "industri": "industrial"}
CITY = {"goteborg": "gothenburg", "malmo": "malmo"}   # small alias table: exonyms and accents

def fold(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]+", " ", s).split()

def standardise(r):
    words = fold(re.sub(r"\(.*?\)", "", r["name"]))          # drop bracketed qualifiers like (Espoo plant)
    text = " ".join(words)
    form = None
    for suffix in sorted(LEGAL, key=len, reverse=True):       # longest legal-form suffix first
        if text.endswith(" " + suffix) or text == suffix:
            form = LEGAL[suffix]; text = text[: -len(suffix)].strip(); break
    text = " ".join(ABBREV.get(w, w) for w in text.split())   # expand abbreviations and translations
    c = r["country"]; c = COUNTRY.get(c.lower(), c.upper())
    city = " ".join(fold(r["city"])); city = CITY.get(city, city)
    return dict(r, name_std=text, legal_form=form, country=c, city_std=city,
                vat=r["vat"].strip().upper() or None, domain=r["domain"] or None, erp_ref=r["erp_ref"] or None)

# Fellegi-Sunter weights: log2(m/u) when a field agrees, log2((1-m)/(1-u)) when it disagrees.
# m = P(agree | same entity), u = P(agree | different entities). Set by hand here; Splink estimates them.
FIELDS = {
    "name_exact":  (0.70, 0.002),
    "name_close":  (0.20, 0.01),     # Jaro-Winkler >= 0.92 but not exact
    "city":        (0.85, 0.05),
    "domain":      (0.90, 0.001),
    "legal_form":  (0.95, 0.30),
}
PRIOR = 1 / 50                        # in a block, roughly 1 pair in 50 is a true match

def w(m, u, agree):
    return math.log2(m / u) if agree else math.log2((1 - m) / (1 - u))

def score(a, b):
    parts, total = {}, math.log2(PRIOR / (1 - PRIOR))
    jw = jellyfish.jaro_winkler_similarity(a["name_std"], b["name_std"])
    if a["name_std"] == b["name_std"]:
        parts["name"] = w(*FIELDS["name_exact"], True)
    elif jw >= 0.92:
        parts["name"] = w(*FIELDS["name_close"], True)
    else:
        parts["name"] = w(*FIELDS["name_exact"], False)
    parts["city"] = w(*FIELDS["city"], a["city_std"] == b["city_std"])
    if a["domain"] and b["domain"]:
        parts["domain"] = w(*FIELDS["domain"], a["domain"] == b["domain"])
    if a["legal_form"] and b["legal_form"]:
        parts["legal_form"] = w(*FIELDS["legal_form"], a["legal_form"] == b["legal_form"])
    total += sum(parts.values())
    return 1 / (1 + 2 ** -total), jw, parts

AUTO, REVIEW = 0.95, 0.50

recs = [standardise(r) for r in csv.DictReader(open("records.csv", encoding="utf-8"))]
by_id = {r["record_id"]: r for r in recs}

# Blocking: only compare records of the same kind in the same country
blocks = defaultdict(list)
for r in recs:
    blocks[(r["kind"], r["country"])].append(r)
all_pairs = sum(1 for k in ["customer", "supplier"] for _ in itertools.combinations([r for r in recs if r["kind"] == k], 2))
candidate = [p for b in blocks.values() for p in itertools.combinations(b, 2)]

decisions = []
for a, b in candidate:
    if a["vat"] and a["vat"] == b["vat"]:
        decisions.append((a, b, "deterministic: same VAT number", 1.0, "match")); continue
    if a["erp_ref"] and b["record_id"] == "erp-" + a["erp_ref"] or b["erp_ref"] and a["record_id"] == "erp-" + b["erp_ref"]:
        decisions.append((a, b, "deterministic: CRM holds ERP number", 1.0, "match")); continue
    if a["vat"] and b["vat"] and a["vat"] != b["vat"]:
        decisions.append((a, b, "deterministic: different VAT numbers", 0.0, "non-match")); continue
    p, jw, parts = score(a, b)
    verdict = "match" if p >= AUTO else "review" if p >= REVIEW else "non-match"
    decisions.append((a, b, f"probabilistic (JW {jw:.2f})", p, verdict))

# Steward decisions override the algorithm: must-link and cannot-link pairs
steward = list(csv.DictReader(open("steward-decisions.csv"))) if os.path.exists("steward-decisions.csv") else []
must = [(d["a"], d["b"]) for d in steward if d["decision"] == "same"]
cannot = {frozenset((d["a"], d["b"])) for d in steward if d["decision"] == "different"}

def conflict(x, y):
    """Hard cannot-link: different VAT numbers or different legal forms, or a steward said so."""
    if frozenset((x["record_id"], y["record_id"])) in cannot: return "steward: different"
    if x["vat"] and y["vat"] and x["vat"] != y["vat"]: return "different VAT numbers"
    if x["legal_form"] and y["legal_form"] and x["legal_form"] != y["legal_form"]: return "different legal forms"
    return None

members = {r["record_id"]: [r] for r in recs}
owner = {r["record_id"]: r["record_id"] for r in recs}
def merge(x, y, why):
    cx, cy = owner[x], owner[y]
    if cx == cy: return None
    for m in members[cx]:
        for n in members[cy]:
            c = conflict(m, n)
            if c: return f"{x} + {y} blocked: {m['record_id']} vs {n['record_id']} have {c}"
    for n in members[cy]: owner[n["record_id"]] = cx
    members[cx] += members.pop(cy)
    return None

reviews = []
for x, y in must:
    merge(x, y, "steward")
edges = sorted([d for d in decisions if d[4] == "match"], key=lambda d: (-d[3], d[0]["record_id"], d[1]["record_id"]))
for a_, b_, how, p, v in edges:
    blocked = merge(a_["record_id"], b_["record_id"], how)
    if blocked and "steward" not in blocked: reviews.append(blocked)
clusters = members

# Survivorship: source priority per attribute
PRIORITY = {"name": ["ERP", "Procurement", "CRM", "ServiceDesk"],
            "domain": ["CRM", "Procurement", "ServiceDesk", "ERP"],
            "city": ["ERP", "Procurement", "CRM", "ServiceDesk"]}
def survive(members, attr, key=None):
    key = key or attr
    for src in PRIORITY[attr]:
        vals = [m[key] for m in members if m["source"] == src and m[key]]
        if vals:
            oldest = min((m for m in members if m["source"] == src and m[key]), key=lambda m: m["record_id"])
            return oldest[key], src
    return None, None

# Identity register: master IDs are opaque, minted once, and reused on every run
REG = "identity-register.json"
register = json.load(open(REG)) if os.path.exists(REG) else {"next": 1, "records": {}}
golden, events, claimed = [], [], set()
SRC_RANK = {"ERP": 0, "Procurement": 1, "CRM": 2, "ServiceDesk": 3}
ordered = sorted(clusters.values(), key=lambda ms: (-len(ms), ms[0]["kind"], min(m["record_id"] for m in ms)))
assigned = {}
for members_ in ordered:
    prior = [(SRC_RANK[m["source"]], m["record_id"], register["records"][m["record_id"]])
             for m in members_ if m["record_id"] in register["records"]]
    choice = next((mid for _, _, mid in sorted(prior) if mid not in claimed), None)
    if choice is None:
        choice = f"NWP-{register['next']:06d}"; register["next"] += 1
    claimed.add(choice)
    for m in members_:
        old = register["records"].get(m["record_id"])
        if old and old != choice:
            events.append(f"{m['record_id']} moved from {old} to {choice}")
        register["records"][m["record_id"]] = choice
    assigned[id(members_)] = choice
used_before = set(json.load(open(REG))["records"].values()) if os.path.exists(REG) else set()
for gone in sorted(used_before - claimed):
    events.append(f"{gone} retired")
for members_ in sorted(ordered, key=lambda ms: assigned[id(ms)]):
    master = assigned[id(members_)]
    members = members_
    name, name_src = survive(members, "name")
    vats = sorted({m["vat"] for m in members if m["vat"]})
    domain, _ = survive(members, "domain")
    city, _ = survive(members, "city")
    golden.append(dict(master=master, kind=members[0]["kind"], name=name, name_from=name_src, vat=vats[0] if vats else None,
                       country=members[0]["country"], city=city, domain=domain, members=[m["record_id"] for m in members]))
json.dump(register, open(REG, "w"), indent=1)

if __name__ == "__main__":
    print(f"records: {len(recs)}  all pairs: {all_pairs}  compared after blocking: {len(candidate)}")
    for a, b, how, p, v in decisions:
        if v != "non-match" or "VAT" in how or p > 0.05:
            print(f"  {v:9s} {p:6.3f}  {a['record_id']:20s} {b['record_id']:20s} {how}")
    print("non-matches:", sum(1 for d in decisions if d[4] == "non-match"))
    print("\nREVIEW QUEUE"); [print("  " + r) for r in reviews]
    print("\nIDENTITY EVENTS"); [print("  " + e) for e in events]
    print("\nGOLDEN RECORDS")
    for g in golden:
        print(f"  {g['master']} {g['kind']:8s} {g['name']!s:24s} vat={g['vat']} domain={g['domain']} <- {', '.join(g['members'])}")
    json.dump(golden, open("golden.json", "w"), indent=1, ensure_ascii=False)
    json.dump(reviews, open("review-queue.json", "w"), indent=1)
    json.dump([dict(a=a["record_id"], b=b["record_id"], method=how, p=round(p, 4), verdict=v) for a, b, how, p, v in decisions],
              open("decisions.json", "w"), indent=1)
