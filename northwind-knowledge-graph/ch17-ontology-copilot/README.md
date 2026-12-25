# Chapter 17 companion files: extending the Northwind ontology with an LLM co-pilot

Requires Python 3.11+: pip install rdflib pyshacl scikit-learn

| File | What it is |
|---|---|
| competency-questions.md | CQ-11 to CQ-13, the purpose of the extension |
| sources/ | Northwind Care terms, warranty policy, FieldServ table definitions |
| northwind-core-v0.4.ttl | Core ontology slice with definitions: the context given to the co-pilot |
| vocab/ | gist core (develop branch) and schema.org release file, used for alignment checks |
| prompt.md | The co-pilot prompt and house style rules (abridged) |
| proposal.json | Recorded co-pilot output: 18 proposed terms with evidence, alignments and CQs |
| copilot_checks.py | Six automated checks; writes check-report.json |
| review-decisions.csv | Decision, reviewer and reason for every proposed term |
| northwind-service-v0.5.ttl, service-shapes.ttl | The reviewed extension and its SHACL shapes |
| northwind-demo.ttl, service-data.ttl, cq/ | Demo graph, sample FieldServ data, CQ-11 to CQ-13 queries |
| test_v05.py, cq-expected.json | Tests for the reviewed extension |
| drift-corpus/, drift.py | Seven recent service documents and the drift detector |

Run:
  python copilot_checks.py   # 18 terms, 8 flagged
  python test_v05.py         # expect 5/5 checks passed
  python drift.py            # 5 uncovered terms
