// Appendix B — Query cheat sheets — listing from Section B.3, as printed in the book.
MATCH (o:Order)-[:PLACED_BY]->(c:Customer) RETURN o.id, c.name
