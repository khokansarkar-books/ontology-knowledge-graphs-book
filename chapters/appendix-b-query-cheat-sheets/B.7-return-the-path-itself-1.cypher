// Appendix B — Query cheat sheets — listing from Section B.7, as printed in the book.
MATCH p = shortestPath((a:Organisation {id: 'NWP-000010'})-[*..8]-(b:Organisation {id: 'NWP-000002'}))
RETURN p
