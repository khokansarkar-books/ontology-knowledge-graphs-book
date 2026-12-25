-- Node and edge views for a property-graph projection of the ERP tables.
-- One row per node or edge; the label column carries the ontology class or property name.
DROP VIEW IF EXISTS pg_nodes;
DROP VIEW IF EXISTS pg_edges;

CREATE VIEW pg_nodes AS
  SELECT 'org/erp-' || KUNNR       AS node_id, 'Organisation' AS label,
         NAME1 AS name, LAND1 AS country, NULL AS order_date, NULL AS amount, NULL AS currency
  FROM KNA1
UNION ALL
  SELECT 'customer/erp-' || KUNNR, 'Customer', NULL, NULL, NULL, NULL, NULL FROM KNA1
UNION ALL
  SELECT 'order/' || VBELN, 'Order', NULL, NULL,
         substr(ERDAT,1,4) || '-' || substr(ERDAT,5,2) || '-' || substr(ERDAT,7,2),
         CAST(NETWR AS REAL), WAERK
  FROM VBAK
UNION ALL
  SELECT DISTINCT SERNR, 'Pump', NULL, NULL, NULL, NULL, NULL FROM VBAP;

CREATE VIEW pg_edges AS
  SELECT 'customer/erp-' || KUNNR AS src, 'PLAYED_BY' AS type, 'org/erp-' || KUNNR AS dst FROM KNA1
UNION ALL
  SELECT 'order/' || VBELN, 'PLACED_BY', 'customer/erp-' || KUNNR FROM VBAK
UNION ALL
  SELECT 'order/' || VBELN, 'CONTAINS', SERNR FROM VBAP;
