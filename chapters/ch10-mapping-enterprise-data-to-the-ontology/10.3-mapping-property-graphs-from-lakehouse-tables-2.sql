-- Chapter 10 — Mapping enterprise data to the ontology — listing from Section 10.3, as printed in the book.
CREATE PROPERTY GRAPH northwind_sales
  VERTEX TABLES (
    kna1 KEY (kunnr) LABEL Customer PROPERTIES (kunnr, name1 AS name),
    vbak KEY (vbeln) LABEL "Order" PROPERTIES (vbeln, netwr AS amount)
  )
  EDGE TABLES (
    vbak AS placed_by KEY (vbeln)
      SOURCE KEY (vbeln) REFERENCES vbak (vbeln)
      DESTINATION KEY (kunnr) REFERENCES kna1 (kunnr)
      LABEL PLACED_BY
  );
