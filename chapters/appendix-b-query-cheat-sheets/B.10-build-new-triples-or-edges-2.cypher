// Appendix B — Query cheat sheets — listing from Section B.10, as printed in the book.
MATCH (s:Supplier)-[:SUPPLIES]->(:Component)-[:PART_OF*1..]->(ps:PumpSeries)<-[:CONTAINS]-(:Order)-[:PLACED_BY]->(c:Customer)
MERGE (c)-[:EXPOSED_TO]->(s)
