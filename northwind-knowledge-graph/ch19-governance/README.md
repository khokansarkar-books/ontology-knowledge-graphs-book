# Chapter 19 companion files: Northwind ontology governance

Requires Python 3.11+: pip install rdflib pyyaml jsonschema

| File | What it is |
|---|---|
| modules/registry.ttl | Module registry: core, service and supply modules with owners |
| modules/core.ttl, service.ttl, supply.ttl | Governed ontology modules; every term carries module, steward, status and change request |
| modules/governance-vocab.ttl | The small governance vocabulary (gov:) |
| change-requests/ | Register of change requests and two decision records (CR-0012 accepted, CR-0013 proposed) |
| glossary.csv | Business glossary mapped to ontology terms |
| contracts/fieldserv-service-agreements.odcs.yaml | A data contract in ODCS 3.2.0 linking fields to ontology terms |
| contracts/odcs-json-schema-v3.2.0.json | The published ODCS 3.2.0 JSON schema, used for validation |
| governance_checks.py | Seven charter rules as checks; writes governance-report.json |
| baseline.json | Known legacy findings that are reported but do not fail the build |

Run: python governance_checks.py
Expect 13 findings (9 errors, 3 warnings, 1 info); 6 are baselined, so the build fails on 3 new errors.
