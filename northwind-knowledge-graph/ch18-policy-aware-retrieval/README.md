# Chapter 18 companion files: policy-aware retrieval for the Northwind assistant

Requires Python 3.11+: pip install rdflib

| File | What it is |
|---|---|
| northwind-demo.ttl | The Chapter 14 demo graph |
| extra-data.trig | Discounts, supply prices, service notes (one with an injected instruction), contacts, supplier risk; fictitious values |
| policy.ttl | Access policies for three roles, as data: whole graphs, row rules, masked properties |
| policy_engine.py | Builds six named graphs and each user's policy view |
| questions/ | Eight questions as SPARQL |
| evaluate.py | Compares no policy, post-filtering and policy views; writes evaluation.json |
| assistant_demo.py | Coverage notes, untrusted-text flagging, delegated identity for tools, explanations with provenance |
| test_policy.py | Seven policy tests |

Run:
  python evaluate.py        # leaked rows: A 18, B 11, C 0
  python assistant_demo.py
  python test_policy.py     # expect 7/7 passed
