# Errata and notes

For *Mastering Enterprise Ontology and Knowledge Graphs*, January 2027 edition.

## Corrections to printed listings

None so far. If you find one, open an issue with the section number, the listing and the error message.

When a correction is made, the printed listing in `chapters/` is updated by pull request and the old version is listed here, so readers with earlier copies can see what changed.

## Pieces added that are not printed in the book

- `northwind-knowledge-graph/run_all.py` runs every exercise and checks the numbers the book prints.
- `northwind-knowledge-graph/requirements.txt` pins the package versions used for testing.
- `ch17-ontology-copilot/vocab/get_vocab.py` downloads the gist and schema.org vocabularies (see below).
- `ch20-ontologyops/history.bundle` holds the Git history and tags used in Chapter 20.
- `.github/workflows/check.yml` runs `run_all.py` on every change to this repository.

## Not included

- **The book's text.** Only code listings are here. The prose, diagrams and cover are not.
- **The gist and schema.org vocabularies** used by Chapter 17. They belong to their publishers (Semantic Arts and schema.org), so `get_vocab.py` downloads the exact files used in the book: gist core from the `develop` branch and schema.org release 29.4.
- **Live LLM calls.** Chapters 12, 16 and 17 use saved model output, so results repeat exactly. The Chapter 12 responses were written for the exercise to include typical failures.
- **A property-graph database.** Cypher and GQL listings are printed for comparison; the exercises run on RDF.

## What was tested

Tested on Python 3.13 with the versions in `requirements.txt`, December 2026.

| Check | Result |
|---|---|
| `run_all.py`: every chapter exercise from 9 to 22 | All checks pass, and the numbers match the book |
| Every Turtle and TriG file in `northwind-knowledge-graph/` | Parses with RDFLib |
| Printed Turtle listings in `chapters/` | Parse with RDFLib once the prefixes from Appendix A.1 and from earlier in each section (such as `map:`, `agent:` and `pol:`) are declared. One exception, below |
| Printed SPARQL listings in `chapters/` | Parse with RDFLib, with the Appendix A.1 prefixes added. `14.1-sparql-in-depth-1.rq` is a graph pattern from inside a query, not a whole query |
| Printed Python, JSON and YAML listings | Parse. `12.2-…json` is a fragment of the extraction schema; the full schema is `ch12-document-extraction/extraction-schema.json` |

Not tested:

- **Cypher and GQL listings** in Chapters 3 and 14 and Appendix B. They were not run against a property-graph engine. GQL support differs between products, so check your engine's documentation.
- **`3.1-rdf-facts-as-triples-2.ttl`** uses RDF 1.2 annotation syntax (`{| … |}`), which RDFLib 7.6 does not yet read. Use a parser with RDF 1.2 support.
- **SQL listings** in Chapters 3 and 10 (SQL/PGQ and PostgreSQL views) were not run against a database. Chapter 10's mappings run on SQLite in the project folder.
- **Cloud services and products** discussed in Chapters 13 and 21 (prices, limits, failover) were checked against vendor documentation in December 2026, not run.
