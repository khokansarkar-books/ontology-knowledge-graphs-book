// Chapter 14 — Querying and serving the knowledge graph — listing from Section 14.2, as printed in the book.
MATCH (t:Organisation {id: 'NWP-000010'}), (c:Organisation {id: 'NWP-000002'})
MATCH route = shortestPath((t)-[*..8]-(c))
RETURN [n IN nodes(route) | coalesce(n.name, n.id)] AS route
