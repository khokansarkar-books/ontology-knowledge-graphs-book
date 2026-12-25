// Appendix B — Query cheat sheets — listing from Section B.2, as printed in the book.
MATCH (o:Order) WHERE o.totalAmount > 10000 RETURN o.id, o.totalAmount
