<div align="center">

<a href="https://www.amazon.com/dp/B0HX15Z84L"><img src="docs/images/cover.jpg" alt="Cover of Mastering Enterprise Ontology and Knowledge Graphs" width="300"></a>

# Mastering Enterprise Ontology and Knowledge Graphs

**Design, Build and Govern the Semantic Foundation for Data Platforms, Analytics and AI Agents**

Companion code for the book by **Khokan Sarkar** · January 2027 edition · Data & AI Mastering Series, Book 4

[**Kindle eBook**](https://www.amazon.com/dp/B0HX15Z84L) · [**Paperback**](https://www.amazon.com/dp/B0HX14B4NF)

</div>

---

## About the book

Finance, sales and service each count customers their own way, and the new AI assistant answers confidently with a number none of them hold. This book fixes that meaning problem at the root. You design an enterprise ontology from real business questions, write it in OWL, validate it with SHACL and load real data into a knowledge graph. Then you ground LLMs and AI agents in that graph with GraphRAG and the Model Context Protocol, and run the whole thing with governance, CI/CD and measured value.

## What you will build

The **Northwind Global knowledge graph**, for a fictional pump manufacturer, one chapter at a time:

- A core ontology in OWL, aligned to gist and schema.org, with a SHACL validation suite
- ERP and CRM data mapped with R2RML and RML, with change data capture
- Entity resolution with steward decisions and stable master identities
- LLM extraction from contracts and emails, with provenance and human review
- Competency questions as a regression test, plus graph analytics
- A GraphRAG assistant compared with vector retrieval on the same questions
- An ontology-driven supplier-risk agent over an MCP server, with checks and approvals
- An LLM co-pilot for ontology changes, and policy-aware retrieval that leaks nothing
- Governance checks, a data contract, a 7-stage CI pipeline, benchmarks and a business case

## What is in this repository

| Folder | Contents |
|---|---|
| [`chapters/`](chapters/) | All 95 code listings printed in the book, one file each, named by section number |
| [`northwind-knowledge-graph/`](northwind-knowledge-graph/) | The runnable project: one folder per chapter from 6 to 22, with data, scripts and tests |
| [`ERRATA.md`](ERRATA.md) | Corrections, what is not included, and what was tested |

## Quick start

You need Python 3.11 or later.

```bash
git clone https://github.com/khokansarkar-books/ontology-knowledge-graphs-book.git
cd ontology-knowledge-graphs-book/northwind-knowledge-graph
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python ch17-ontology-copilot/vocab/get_vocab.py
python run_all.py
```

`run_all.py` runs every chapter's exercise in a temporary copy and checks the results the book prints. It takes about two minutes and should end with `All checks passed`. To run one chapter, pass its folder: `python run_all.py ch16`.

No database server, cloud account or API key is needed. The graph runs in memory with RDFLib, Oxigraph and pySHACL, and the LLM steps use saved model output.

## Inside the book

<p align="center"><img src="docs/images/figure-4-1-reference-architecture.png" alt="Five layers from data sources to consumers, with governance and operations alongside" width="760"></p>
<p align="center"><em>Figure 4.1 — The enterprise ontology reference architecture.</em></p>

<p align="center"><img src="docs/images/figure-1-6-northwind-roadmap.png" alt="Five book parts as rising steps, each adding a layer to the Northwind knowledge graph" width="760"></p>
<p align="center"><em>Figure 1.6 — The Northwind Global roadmap. Each part of the book adds one layer to the knowledge graph.</em></p>

<p align="center"><img src="docs/images/figure-16-3-agent-action-request.png" alt="An agent's proposal passes five server checks and is rejected, executed or sent for approval, and every request is logged" width="760"></p>
<p align="center"><em>Figure 16.3 — The life of an action request. The agent proposes; checks and people decide; everything is recorded.</em></p>

<div align="center">

**Get the book:** [Kindle eBook](https://www.amazon.com/dp/B0HX15Z84L) · [Paperback](https://www.amazon.com/dp/B0HX14B4NF)

</div>

## On the website

- [Posts from this book](https://khokansarkar-books.github.io/books/ontology-knowledge-graphs/#posts): short, practical fixes for real problems

## Also in the Data & AI Mastering Series

- **Mastering ClickHouse** — real-time analytics at scale
- **Mastering Microsoft Fabric and Fabric IQ** — Microsoft's unified data and analytics platform
- **Mastering DuckDB and MotherDuck** — in-process analytics, from laptop to cloud
- **Mastering Enterprise Ontology and Knowledge Graphs** — this book

[See all books by Khokan Sarkar on Amazon](https://www.amazon.com/s?k=Khokan+Sarkar+Mastering)

## Found a problem?

Open an issue with the section number and the error message. Corrections are listed in [`ERRATA.md`](ERRATA.md).

## Licence

The code and data in this repository are under the [MIT licence](LICENSE). The book's text, diagrams, cover and the images in `docs/images` are copyright © 2026 Khokan Sarkar, all rights reserved.

Northwind Global and every person, company and data value in it are fictional. Product and company names mentioned in the code are trademarks of their owners. This is an independent project, not affiliated with or endorsed by any of the vendors or standards bodies it mentions.
