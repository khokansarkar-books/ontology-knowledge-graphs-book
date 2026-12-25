# Chapter 15 companion files: Northwind supply-chain Q&A assistant

Requires Python 3.10+: pip install rdflib scikit-learn

| File | What it is |
|---|---|
| corpus/ | 15 documents: contracts, email, supplier forms, service notes, order confirmations, installed-base report |
| northwind-demo.ttl, extracted-graph.trig | The Chapter 14 demo graph and the Chapter 12 extracted layer |
| northwind-vocabulary-v0.3.ttl | Ontology vocabulary used by the query check (classes, properties and risk-category concepts) |
| eval-set.json | Eight questions with reference answers and required facts |
| llm-plans.json | Recorded model decisions: tool choices, entity mentions and generated SPARQL (replace with live calls) |
| vector_rag.py | Document retrieval baseline (TF-IDF top 3, standing in for embeddings) |
| graph_tools.py | Entity linking, named query tools, ontology-based query check, verbalised context |
| assistant.py | Runs both paths on the eval set and scores context recall and context size |
| results.json | Output of the last run |

Run: python assistant.py    (expect mean context recall: documents 0.54, graph 1.00)
