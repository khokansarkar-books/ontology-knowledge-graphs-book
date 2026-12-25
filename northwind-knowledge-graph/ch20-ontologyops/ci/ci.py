"""CI pipeline for the Northwind ontology (Chapter 20). Run on every pull request and on main.

Stages: 1 syntax  2 version metadata  3 SHACL on sample data  4 competency questions
        5 governance checks  6 semantic diff and release rules  7 build release artefacts
Exit code 0 only if every stage passes."""
import csv, json, subprocess, sys
from pathlib import Path
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import OWL, XSD
from pyshacl import validate
sys.path.insert(0, str(Path(__file__).parent))
import semdiff

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"; BUILD.mkdir(exist_ok=True)
results = []
def stage(name, ok, detail=""):
    results.append((name, ok)); print(f"{'PASS' if ok else 'FAIL'}  {name}{('  ' + detail) if detail else ''}")

version = (ROOT / "VERSION").read_text().strip()
tags = subprocess.run(["git", "tag", "--sort=-v:refname"], cwd=ROOT, capture_output=True, text=True).stdout.split()
base = tags[0] if tags else None
print(f"Version {version}; comparing with last release {base}\n")

# 1 syntax
bad = []
for f in sorted(ROOT.rglob("*.ttl")):
    if "build" in f.parts: continue
    try: Graph().parse(f)
    except Exception as e: bad.append(f"{f.name}: {str(e)[:80]}")
stage("1 syntax: all Turtle files parse", not bad, "; ".join(bad))

# 2 version metadata
hdr = Graph().parse(ROOT / "ontology/northwind.ttl")
ont = URIRef("https://data.northwind.example/ontology/")
vi, viri = str(hdr.value(ont, OWL.versionInfo)), str(hdr.value(ont, OWL.versionIRI))
ok = vi == version and viri.endswith(f"/{version}/") and f"## {version}" in (ROOT / "CHANGELOG.md").read_text()
stage("2 version: VERSION, owl:versionInfo, owl:versionIRI and CHANGELOG agree", ok, f"{vi} / {viri}")

# 3 SHACL on sample data
data = Graph()
for f in ["ontology/core.ttl", "ontology/service.ttl", "data/northwind-demo.ttl", "data/service-data.ttl"]:
    data.parse(ROOT / f)
conforms, _, _ = validate(data, shacl_graph=Graph().parse(ROOT / "shapes/service-shapes.ttl"))
stage("3 SHACL: sample data conforms to shapes", conforms)

# 4 competency questions
def short(x):
    s = str(x)
    for p, ns in [("asset:", "/id/asset/"), ("case:", "/id/case/")]:
        if ns in s: return p + s.split(ns)[1]
    return s
expected = json.loads((ROOT / "cq/expected.json").read_text())
bind = {"today": Literal("2026-12-19", datatype=XSD.date), "now": Literal("2026-12-18T18:00:00", datatype=XSD.dateTime)}
fails = []
for name, exp in expected.items():
    rows = [[short(v) for v in r] for r in data.query((ROOT / "cq" / f"{name}.rq").read_text(), initBindings=bind)]
    if rows != exp: fails.append(name)
stage(f"4 competency questions: {len(expected) - len(fails)}/{len(expected)} answer as expected", not fails, ", ".join(fails))

# 5 governance checks (Chapter 19)
g = subprocess.run([sys.executable, str(ROOT / "ci/governance_checks.py")], cwd=ROOT, capture_output=True, text=True)
summary = [l for l in g.stdout.splitlines() if l.startswith("Baseline")]
stage("5 governance: no new errors beyond the baseline", g.returncode == 0, summary[0] if summary else g.stderr[-200:])

# 6 semantic diff and release rules
if base:
    changes = semdiff.diff(base, version)
    req = semdiff.required_bump(changes)
    old = base.lstrip("v")
    o, n = semdiff.vt(old), semdiff.vt(version)
    if n[0] > o[0] or (o[0] == 0 and n[1] > o[1]): allows = "major"      # in 0.x a minor release may break (policy)
    elif n[1] > o[1] or (o[0] == 0 and n[2] > o[2]): allows = "minor"
    elif n[2] > o[2]: allows = "patch"
    else: allows = "none"
    rank = {"none": 0, "patch": 1, "minor": 2, "major": 3}
    print("\n   Semantic changes since", base)
    for c in changes: print(f"     [{c[0]:6}] {c[1]:20} {c[2]}")
    problems = []
    if rank[req] > rank[allows]:
        problems.append(f"changes need a {req} release; {old} -> {version} allows {allows}")
    problems += [c[2] for c in changes if c[0] == "policy"]
    if req == "major":
        crs = list(csv.DictReader(open(ROOT / "governance/change-requests/register.csv")))
        if not any(r.get("lane") == "breaking" and r["status"] == "accepted" for r in crs if version in r["title"]):
            problems.append(f"breaking changes need an accepted breaking-lane change request for {version}")
    changed = sorted({c[2].split()[0] for c in changes if c[0] in ("major",) and c[2].startswith("nw:")})
    impact = semdiff.consumers_of(changed)
    for f, t in impact: problems.append(f"consumer {f} still uses {t}")
    stage(f"6 release rules: changes need {req}, version allows {allows}", not problems, "; ".join(problems))
    (BUILD / "semdiff.json").write_text(json.dumps({"base": base, "version": version, "required": req, "changes": changes}, indent=2))
else:
    stage("6 release rules: first release, nothing to compare", True)

# 7 build release artefacts only if everything passed
if all(ok for _, ok in results):
    merged = Graph()
    for f in ["northwind.ttl", "core.ttl", "service.ttl", "supply.ttl"]:
        merged.parse(ROOT / "ontology" / f)
    merged.serialize(BUILD / f"northwind-{version}.ttl", format="turtle")
    stage(f"7 build: build/northwind-{version}.ttl ({len(merged)} triples)", True)
else:
    stage("7 build: skipped because an earlier stage failed", False)
print(f"\n{'PIPELINE PASSED' if all(ok for _, ok in results) else 'PIPELINE FAILED'}")
sys.exit(0 if all(ok for _, ok in results) else 1)
