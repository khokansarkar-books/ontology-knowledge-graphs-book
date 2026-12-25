// Appendix B — Query cheat sheets — listing from Section B.5, as printed in the book.
MATCH (o:Order)-[:PLACED_BY]->(c:Customer)
RETURN c.id, count(o) AS orders ORDER BY orders DESC LIMIT 10
