-- Chapter 10 — Mapping enterprise data to the ontology — listing from Section 10.3, as printed in the book.
CREATE VIEW pg_edges AS
  SELECT 'customer/erp-' || KUNNR AS src, 'PLAYED_BY' AS type,
         'org/erp-' || KUNNR AS dst FROM KNA1
UNION ALL
  SELECT 'order/' || VBELN, 'PLACED_BY', 'customer/erp-' || KUNNR FROM VBAK
UNION ALL
  SELECT 'order/' || VBELN, 'CONTAINS', SERNR FROM VBAP;
