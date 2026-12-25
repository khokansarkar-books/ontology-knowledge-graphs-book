# Chapter 12 companion files: extracting supplier risks from contracts

Requires Python 3.10+: pip install jsonschema rdflib pyshacl

| File | What it is |
|---|---|
| docs/ | Three sample supply contracts and one email |
| prompt.md | The extraction prompt (definitions, rules, document placeholder) |
| extraction-schema.json | JSON Schema for the model's output |
| responses/ | Recorded model responses, one per document, written for this exercise to include typical failures |
| masters.json | Supplier master records from Chapter 11 |
| pipeline.py | Schema check, grounding check, entity linking, routing, RDF with PROV-O provenance |
| extracted-graph.trig | The extracted layer (116 triples) |
| extracted-shapes.ttl | SHACL shape for extracted facts |
| separation-check.rq | Release test: the extracted layer must not describe master or source records |
| cq-supplier-risks.rq | Accepted risks joined to supplier master data (load with ../ch11 identity-graph.trig) |

Run: python pipeline.py

To use a live model, send prompt.md (with the document filled in) and extraction-schema.json to a model
with a structured-output mode, save each response as responses/<document_id>.json, and run pipeline.py.
