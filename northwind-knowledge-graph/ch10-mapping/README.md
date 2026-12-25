# Chapter 10 companion files: mapping Northwind ERP and CRM data

Requires Python 3.10+: pip install morph-kgc sqlalchemy pyshacl rdflib

| File | What it is |
|---|---|
| build_erp.py | Creates erp.db, the sample SAP-style tables KNA1, VBAK and VBAP |
| crm_accounts.json | Sample CRM export: accounts and contacts |
| northwind-erp.r2rml.ttl | R2RML mapping for the ERP, as first written (includes map:Pump) |
| northwind-erp-fixed.r2rml.ttl | The same mapping after the ownership fix (map:Pump removed) |
| northwind-crm.rml.ttl | RML mapping for the CRM JSON |
| config.ini | Morph-KGC configuration for both sources |
| changes.json | The CDC batch: one update, two creates, one delete |
| apply_cdc.py | Subject-scoped replace for the change batch |
| pg_views.sql | Node and edge views for the property-graph projection |
| northwind-graph.trig | Mapped graph (83 triples, before the fix) |

Steps:
1. python build_erp.py
2. python -c "import morph_kgc; morph_kgc.materialize('config.ini').serialize('northwind-graph.trig', format='trig')"
3. Validate with the Chapter 9 shapes: expect 2 violations on customer/erp-0000109999
4. python apply_cdc.py, then compare with a full rebuild
5. To see the fix, swap in northwind-erp-fixed.r2rml.ttl and repeat steps 1, 2 and 4
