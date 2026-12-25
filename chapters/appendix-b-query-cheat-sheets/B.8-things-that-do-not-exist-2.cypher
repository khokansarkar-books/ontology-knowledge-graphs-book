// Appendix B — Query cheat sheets — listing from Section B.8, as printed in the book.
MATCH (c:Customer) WHERE NOT EXISTS { (:Order)-[:PLACED_BY]->(c) } RETURN c.id
