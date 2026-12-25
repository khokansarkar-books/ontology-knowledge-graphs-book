// Chapter 3 — The two graph worlds: RDF and property graphs — listing from Section 3.3, as printed in the book.
MATCH (:Supplier {id: 'acme-castings'})-[:SUPPLIES]->(:Component)
      -[:PART_OF*1..5]->(p:Pump)<-[:OWNS]-(c:Customer)
RETURN DISTINCT c.name AS customerName
