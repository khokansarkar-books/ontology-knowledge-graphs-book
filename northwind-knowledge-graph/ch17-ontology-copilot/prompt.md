# Co-pilot prompt (abridged)
You are helping extend the Northwind enterprise ontology. Propose the classes and properties needed to answer
the competency questions below, using only the sources provided.

Rules (house style):
- Reuse existing terms from the core slice whenever they fit. Do not propose a new term for an existing concept.
- Classes in UpperCamelCase, properties in lowerCamelCase, no underscores. Labels in lower case.
- Definitions follow genus + differentia: "A <parent> that <distinguishing features>." Never repeat the label as its own definition.
- Parties and their capacities follow the party-role pattern: customer, supplier and similar are roles.
- Code lists (statuses, tiers, categories) are SKOS concepts in a concept scheme, not subclasses.
- Every term cites at least one exact quote from a source document, and names the competency questions it serves.
- Alignments may only use terms from the supplied gist and schema.org files.

Return JSON matching proposal-schema.json.
Inputs: competency-questions.md, northwind-core-v0.4.ttl, sources/*, vocab/gistCore.ttl, vocab/schemaorg.ttl
