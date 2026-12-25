# Chapter 11 companion files: resolving Northwind customers and suppliers

Requires Python 3.10+: pip install jellyfish rdflib

| File | What it is |
|---|---|
| records.csv | 18 source records: 12 customers (ERP, CRM, service desk), 6 suppliers (ERP, procurement) |
| resolve.py | Standardise, block, rules, Fellegi-Sunter scoring, constrained clustering, survivorship, identity register |
| steward-decisions.csv | The steward's two Brennwerk decisions (remove it to reproduce run 1) |
| to_rdf.py | Writes masters and identity links to identity-graph.trig |
| identity-graph.trig | The resulting identity graph (153 triples) |
| cq-orders-by-master.rq | Joins Chapter 10 ERP orders to CRM data through master records |
| run1.txt, run2.txt | Output of the first run and of the run after the steward's decisions |

Reproduce:
1. Move steward-decisions.csv aside, delete identity-register.json, run python resolve.py (run 1: one review item)
2. Put steward-decisions.csv back, run python resolve.py again (run 2: one record moved, no other IDs change)
3. python to_rdf.py
4. Load identity-graph.trig with the Chapter 10 northwind-graph.trig and run cq-orders-by-master.rq
