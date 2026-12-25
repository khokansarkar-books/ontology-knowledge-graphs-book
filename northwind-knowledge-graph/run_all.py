"""Run every chapter's exercise and check the results the book prints.

Each chapter runs in a temporary copy, so the files in this repository are not changed.
Usage:   python run_all.py            (all chapters, about 2 minutes)
         python run_all.py ch16 ch17  (only these chapters)
Chapter 17 needs the two vocabularies first:  python ch17-ontology-copilot/vocab/get_vocab.py
"""
import shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).parent
PY = sys.executable
VALIDATE = (f'{PY} -c "from rdflib import Graph; from pyshacl import validate; '
            "d=Graph().parse('sample-data.ttl'); s=Graph().parse('northwind-shapes.ttl'); o=Graph().parse('northwind-core.ttl'); "
            "ok,_,t=validate(d,shacl_graph=s,ont_graph=o,inference='rdfs'); print(t.splitlines()[2])\"")
MATERIALISE = f'{PY} -c "import morph_kgc; print(len(morph_kgc.materialize(\'config.ini\')), \'triples\')"'

# chapter folder -> list of (command, text the output must contain)
STEPS = {
    "ch09-validation": [(VALIDATE, "Results (4)")],
    "ch10-mapping": [(f"{PY} build_erp.py", ""), (MATERIALISE, "83 triples"), (f"{PY} apply_cdc.py", "total 83 -> 85")],
    "ch11-entity-resolution": [(f"{PY} resolve.py", "NWP-000009"), (f"{PY} to_rdf.py", "identity graph triples")],
    "ch12-document-extraction": [(f"{PY} pipeline.py", "'accepted': 5, 'review': 2, 'reject': 2")],
    "ch13-platform-scorecard": [(f"{PY} scorecard.py", "Enterprise RDF store")],
    "ch14-querying": [(f"{PY} test_cqs.py", "10/10 competency questions pass"), (f"{PY} analytics.py", "Shortest path")],
    "ch15-graphrag": [(f"{PY} assistant.py", "graph 1.00")],
    "ch16-supplier-risk-agent": [(f"{PY} agent.py", ""), (f"{PY} approvals.py", ""), (f"{PY} test_guards.py", "14/14 guard tests passed")],
    "ch17-ontology-copilot": [(f"{PY} copilot_checks.py", "Flags by check"), (f"{PY} test_v05.py", "5/5 checks passed"), (f"{PY} drift.py", "")],
    "ch18-policy-aware-retrieval": [(f"{PY} evaluate.py", "Total leaked rows: {'A': 18, 'B': 11, 'C': 0}"), (f"{PY} test_policy.py", "7/7 policy tests passed")],
    "ch19-governance": [(f"{PY} governance_checks.py", "3 new errors -> build FAILS")],
    "ch20-ontologyops": [(f"{PY} ci/ci.py", "PIPELINE PASSED")],
    "ch21-performance": [(f"{PY} bench.py 20000", "Q3==Q4 True"), (f"{PY} incremental.py", "2 results"), (f"{PY} cache.py", "2111"), (f"{PY} cost.py", "$    669/month")],
    "ch22-value": [(f"{PY} scorecard.py", '"terms_used_by_2plus": 7'), (f"{PY} business_case.py", "payback month 37")],
}

def main(selected):
    failures = 0
    for folder, steps in STEPS.items():
        if selected and not any(folder.startswith(s) for s in selected):
            continue
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / folder
            shutil.copytree(HERE / folder, work)
            for cmd, expect in steps:
                r = subprocess.run(cmd, shell=True, cwd=work, capture_output=True, text=True, timeout=900)
                out = r.stdout + r.stderr
                ok = r.returncode == 0 and expect in out
                # Chapter 19's checker exits non-zero on purpose: the book shows the build failing.
                if folder == "ch19-governance" and expect in out:
                    ok = True
                print(f"{'PASS' if ok else 'FAIL'}  {folder:30} {cmd.split(' ', 1)[1][:45]}")
                if not ok:
                    failures += 1
                    print("      expected:", expect or "(exit code 0)")
                    print("      " + "\n      ".join(out.strip().splitlines()[-8:]))
    print(f"\n{'All checks passed' if not failures else f'{failures} check(s) failed'}")
    return failures

if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1:]) else 0)
