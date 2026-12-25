-- Chapter 3 — The two graph worlds: RDF and property graphs — listing from Section 3.3, as printed in the book.
SELECT DISTINCT customer_name
FROM GRAPH_TABLE ( northwind_graph
  MATCH (s IS Supplier WHERE s.id = 'acme-castings')
        -[IS SUPPLIES]->(IS Component)
        -[IS PART_OF]->{1,5}(p IS Pump)<-[IS OWNS]-(c IS Customer)
  COLUMNS (c.name AS customer_name)
);
