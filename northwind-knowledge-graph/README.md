# The Northwind Global knowledge graph

The running project from *Mastering Enterprise Ontology and Knowledge Graphs*. Northwind Global is a fictional pump manufacturer whose sales, supply chain, finance and service run on separate systems. Each folder below is one chapter's hands-on exercise, and together they build the knowledge graph from the first ontology to a governed, measured platform.

Every person, company and data value here is fictional.

## Set up

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python ch17-ontology-copilot/vocab/get_vocab.py   # downloads gist and schema.org for Chapter 17
python run_all.py                  # runs every exercise and checks the results the book prints
```

Python 3.11 or later. `run_all.py` copies each folder to a temporary directory before running it, so your copy stays clean. Each folder also has its own `README.md` with the steps in the order the book uses them.

## Folders

| Folder | Chapter | What it does | Expected result |
|---|---|---|---|
| `ch06-core-ontology/` | 6 | The Northwind core ontology in OWL | Parses; loaded by later chapters |
| `ch07-alignment/` | 7 | Alignment to gist and mappings to schema.org | Parses |
| `ch08-design-patterns/` | 8 | Party–role, event, qualified relation and value patterns; the flawed draft before and after refactoring | Parses |
| `ch09-validation/` | 9 | SHACL suite, sample data built to fail, a rule and a competency question | 3 violations and 1 warning, as in the book's table |
| `ch10-mapping/` | 10 | A small ERP in SQLite, R2RML and RML mappings run with Morph-KGC, change data capture | 83 triples, then 85 after the changes |
| `ch11-entity-resolution/` | 11 | Matching, decision bands, steward decisions and master identities | Run 1: one review item; run 2: one record moved |
| `ch12-document-extraction/` | 12 | Schema check, grounding, entity linking and provenance for LLM extraction (recorded responses) | 5 accepted, 2 to review, 2 rejected |
| `ch13-platform-scorecard/` | 13 | Weighted platform scorecard and its sensitivity test | Scores and ranking printed |
| `ch14-querying/` | 14 | Ten competency questions as a regression test; graph analytics with NetworkX | 10/10 pass; shortest supply path |
| `ch15-graphrag/` | 15 | Vector retrieval against graph retrieval on the same questions | Context recall 0.54 against 1.00 |
| `ch16-supplier-risk-agent/` | 16 | An MCP server over the graph, an agent client, the action pipeline and approvals | 14/14 guard tests pass |
| `ch17-ontology-copilot/` | 17 | Checks on an LLM's ontology proposal, version 0.5 tests and drift detection | 8 of 18 terms flagged; 5/5 tests pass |
| `ch18-policy-aware-retrieval/` | 18 | Policy views built before retrieval, compared with no policy and post-filtering | Leaked rows 18, 11 and 0; 7/7 tests pass |
| `ch19-governance/` | 19 | Domain modules, change requests, glossary, an ODCS data contract and governance checks | 13 findings; build fails on 3 new errors, as the book shows |
| `ch20-ontologyops/` | 20 | The ontology as a Git repository with a 7-stage CI pipeline, semantic diff and monitoring | Pipeline passes at version 0.6.0 |
| `ch21-performance/` | 21 | Benchmark at several sizes, incremental SHACL, a version-keyed cache and a cost model | Q3 and Q4 agree; incremental 16–20 times faster |
| `ch22-value/` | 22 | Value scorecard from earlier chapters' files and a five-year business case | Payback in month 37 |

Chapters 1 to 5 have no code to run beyond the listings in [`../chapters/`](../chapters/).

## Notes on some folders

- **Chapters 12, 16 and 17 use saved LLM output.** The model responses (Chapter 12, written for the exercise to include typical failures), the agent's plan (Chapter 16) and the co-pilot's proposal (Chapter 17) are stored as JSON, so the exercises give the same results on every run without an API key. Each folder's README lists the saved files; replace them with your own model's output to run the checks on it.
- **Chapter 16** runs a real MCP server and client (MCP Python SDK 2.x over stdio). Only the agent's plan is recorded.
- **Chapter 20's Git history** is in `ch20-ontologyops/history.bundle`, with the tags `v0.5.0`, `v0.5.1` and `v0.6.0` used in the chapter. To replay it:
  ```bash
  git clone ch20-ontologyops/history.bundle northwind-ontology
  ```
  The workflow in `ch20-ontologyops/.github/` is the one printed in the book. It runs once that folder is its own repository. This repository's own checks are in `/.github/workflows/check.yml`.
- **Chapter 21** runs at 20,000 pumps in `run_all.py` to stay quick. Run `python bench.py 20000 200000 1000000` for all three sizes in the book; the largest needs about 1 GB of disk and a few minutes.
