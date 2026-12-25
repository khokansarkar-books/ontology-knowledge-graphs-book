// Appendix B — Query cheat sheets — listing from Section B.6, as printed in the book.
MATCH (:Component {id: 'IMP-77'})-[:PART_OF*1..]->(s:PumpSeries)
RETURN DISTINCT s.id
