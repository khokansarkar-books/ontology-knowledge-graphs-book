// Chapter 14 — Querying and serving the knowledge graph — listing from Section 14.2, as printed in the book.
MATCH (acme:Organisation {id: 'NWP-000003'})<-[:PLAYED_BY]-(:Supplier)
      -[:SUPPLIES]->(:Component)-[:PART_OF*1..]->(pump:Pump)
      -[:OWNED_BY]->(:Customer)-[:PLAYED_BY]->(customer:Organisation)
RETURN DISTINCT customer.name
