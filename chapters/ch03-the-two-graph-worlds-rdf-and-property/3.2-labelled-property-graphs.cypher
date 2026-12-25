// Chapter 3 — The two graph worlds: RDF and property graphs — listing from Section 3.2, as printed in the book.
CREATE (s:Supplier {id: 'acme-castings', name: 'Acme Castings Ltd'})
CREATE (p:Impeller {partNumber: 'IMP-77'})
CREATE (s)-[:SUPPLIES {contract: 'C-2291', validFrom: date('2024-03-01')}]->(p)
