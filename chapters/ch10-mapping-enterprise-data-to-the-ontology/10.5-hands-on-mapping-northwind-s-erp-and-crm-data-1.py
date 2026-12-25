# Chapter 10 — Mapping enterprise data to the ontology — listing from Section 10.5, as printed in the book.
import morph_kgc
graph = morph_kgc.materialize("config.ini")
graph.serialize("northwind-graph.trig", format="trig")
