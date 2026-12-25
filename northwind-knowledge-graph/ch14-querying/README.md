# Chapter 14 companion files: answering Northwind's competency questions

Requires Python 3.10+: pip install rdflib networkx

| File | What it is |
|---|---|
| northwind-demo.ttl | Integrated Northwind demo graph (250 triples): masters, roles, sites, pumps, parts, agreements, orders, cases, actions |
| cq/cq-01.rq ... cq-10.rq | The ten competency questions as SPARQL, with their parameters |
| cq/cq-x-acme-exposure.rq | Cross-layer query joining accepted extracted risks (Chapter 12) |
| cq/extra-unsourced-components.rq | The proposed CQ-11: components with no supply agreement in force |
| cq-expected.json | Expected answer for every competency question |
| test_cqs.py | Regression test: runs every CQ and compares with the expected answer |
| run_cqs.py | Runs all queries and prints results and timings (needs extracted-graph.trig for the cross-layer query) |
| analytics.py | Property-graph projection and NetworkX analytics: reach, betweenness, Louvain communities, shortest path |

Run: python test_cqs.py     (expect 10/10 competency questions pass)
     python analytics.py

Dates in the queries are fixed to 18 December 2026 so results are reproducible; in production, bind today's date.
