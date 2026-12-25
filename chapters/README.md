# Listings by chapter

Every code listing printed in the book, one file each, named by section number. Files are kept exactly as printed, with one comment line added at the top saying where the listing comes from.

**Fragment** means the listing is part of a larger file: it relies on prefixes declared in Appendix A.1 or earlier in the same section. The complete, runnable versions are in [`../northwind-knowledge-graph/`](../northwind-knowledge-graph/).

95 listings in total. Chapters 1, 4 and 13 print no code listings.

## Chapter 2 — Ontologies, taxonomies and knowledge graphs explained

| File | Section | Language | Notes |
|---|---|---|---|
| [`2.1-the-semantic-spectrum.ttl`](ch02-ontologies-taxonomies-and-knowledge/2.1-the-semantic-spectrum.ttl) | 2.1 | Turtle | Fragment |

## Chapter 3 — The two graph worlds: RDF and property graphs

| File | Section | Language | Notes |
|---|---|---|---|
| [`3.1-rdf-facts-as-triples-1.ttl`](ch03-the-two-graph-worlds-rdf-and-property/3.1-rdf-facts-as-triples-1.ttl) | 3.1 | Turtle |  |
| [`3.1-rdf-facts-as-triples-2.ttl`](ch03-the-two-graph-worlds-rdf-and-property/3.1-rdf-facts-as-triples-2.ttl) | 3.1 | Turtle | RDF 1.2 syntax (needs an RDF 1.2 parser) |
| [`3.2-labelled-property-graphs.cypher`](ch03-the-two-graph-worlds-rdf-and-property/3.2-labelled-property-graphs.cypher) | 3.2 | Cypher | Not run (no property-graph engine in the test setup) |
| [`3.3-query-languages-one-question-four-ways-1.rq`](ch03-the-two-graph-worlds-rdf-and-property/3.3-query-languages-one-question-four-ways-1.rq) | 3.3 | SPARQL |  |
| [`3.3-query-languages-one-question-four-ways-2.cypher`](ch03-the-two-graph-worlds-rdf-and-property/3.3-query-languages-one-question-four-ways-2.cypher) | 3.3 | Cypher | Not run (no property-graph engine in the test setup) |
| [`3.3-query-languages-one-question-four-ways-3.gql`](ch03-the-two-graph-worlds-rdf-and-property/3.3-query-languages-one-question-four-ways-3.gql) | 3.3 | GQL | Not run (no property-graph engine in the test setup) |
| [`3.3-query-languages-one-question-four-ways-4.sql`](ch03-the-two-graph-worlds-rdf-and-property/3.3-query-languages-one-question-four-ways-4.sql) | 3.3 | SQL |  |

## Chapter 5 — Ontology design methodology

| File | Section | Language | Notes |
|---|---|---|---|
| [`5.5-hands-on-northwind-competency-questions.yaml`](ch05-ontology-design-methodology/5.5-hands-on-northwind-competency-questions.yaml) | 5.5 | YAML |  |

## Chapter 6 — Modelling with RDF, RDFS and OWL

Runnable code: [`northwind-knowledge-graph/ch06-core-ontology/`](../northwind-knowledge-graph/ch06-core-ontology/)

| File | Section | Language | Notes |
|---|---|---|---|
| [`6.1-rdfs-foundations-1.ttl`](ch06-modelling-with-rdf-rdfs-and-owl/6.1-rdfs-foundations-1.ttl) | 6.1 | Turtle | Fragment |
| [`6.1-rdfs-foundations-2.ttl`](ch06-modelling-with-rdf-rdfs-and-owl/6.1-rdfs-foundations-2.ttl) | 6.1 | Turtle | Fragment |
| [`6.2-owl-essentials-1.ttl`](ch06-modelling-with-rdf-rdfs-and-owl/6.2-owl-essentials-1.ttl) | 6.2 | Turtle | Fragment |
| [`6.2-owl-essentials-2.ttl`](ch06-modelling-with-rdf-rdfs-and-owl/6.2-owl-essentials-2.ttl) | 6.2 | Turtle | Fragment |
| [`6.2-owl-essentials-3.ttl`](ch06-modelling-with-rdf-rdfs-and-owl/6.2-owl-essentials-3.ttl) | 6.2 | Turtle | Fragment |
| [`6.4-hands-on-the-northwind-core-ontology-1.ttl`](ch06-modelling-with-rdf-rdfs-and-owl/6.4-hands-on-the-northwind-core-ontology-1.ttl) | 6.4 | Turtle |  |
| [`6.4-hands-on-the-northwind-core-ontology-2.ttl`](ch06-modelling-with-rdf-rdfs-and-owl/6.4-hands-on-the-northwind-core-ontology-2.ttl) | 6.4 | Turtle | Fragment |
| [`6.4-hands-on-the-northwind-core-ontology-3.ttl`](ch06-modelling-with-rdf-rdfs-and-owl/6.4-hands-on-the-northwind-core-ontology-3.ttl) | 6.4 | Turtle | Fragment |

## Chapter 7 — Upper ontologies, standards and reuse

Runnable code: [`northwind-knowledge-graph/ch07-alignment/`](../northwind-knowledge-graph/ch07-alignment/)

| File | Section | Language | Notes |
|---|---|---|---|
| [`7.5-hands-on-aligning-northwind-to-gist-and-schema-1.ttl`](ch07-upper-ontologies-standards-and-reuse/7.5-hands-on-aligning-northwind-to-gist-and-schema-1.ttl) | 7.5 | Turtle |  |
| [`7.5-hands-on-aligning-northwind-to-gist-and-schema-2.ttl`](ch07-upper-ontologies-standards-and-reuse/7.5-hands-on-aligning-northwind-to-gist-and-schema-2.ttl) | 7.5 | Turtle |  |

## Chapter 8 — Ontology design patterns and anti-patterns

Runnable code: [`northwind-knowledge-graph/ch08-design-patterns/`](../northwind-knowledge-graph/ch08-design-patterns/)

| File | Section | Language | Notes |
|---|---|---|---|
| [`8.1-the-party-role-pattern.ttl`](ch08-ontology-design-patterns/8.1-the-party-role-pattern.ttl) | 8.1 | Turtle | Fragment |
| [`8.2-the-event-pattern.ttl`](ch08-ontology-design-patterns/8.2-the-event-pattern.ttl) | 8.2 | Turtle | Fragment |
| [`8.3-relationships-that-carry-their-own-facts.ttl`](ch08-ontology-design-patterns/8.3-relationships-that-carry-their-own-facts.ttl) | 8.3 | Turtle | Fragment |
| [`8.4-time-units-money-and-geography-1.ttl`](ch08-ontology-design-patterns/8.4-time-units-money-and-geography-1.ttl) | 8.4 | Turtle | Fragment |
| [`8.4-time-units-money-and-geography-2.ttl`](ch08-ontology-design-patterns/8.4-time-units-money-and-geography-2.ttl) | 8.4 | Turtle | Fragment |
| [`8.7-hands-on-refactoring-a-flawed-northwind-draft-1.ttl`](ch08-ontology-design-patterns/8.7-hands-on-refactoring-a-flawed-northwind-draft-1.ttl) | 8.7 | Turtle | Fragment |
| [`8.7-hands-on-refactoring-a-flawed-northwind-draft-2.ttl`](ch08-ontology-design-patterns/8.7-hands-on-refactoring-a-flawed-northwind-draft-2.ttl) | 8.7 | Turtle | Fragment |

## Chapter 9 — Validation and reasoning with SHACL and OWL

Runnable code: [`northwind-knowledge-graph/ch09-validation/`](../northwind-knowledge-graph/ch09-validation/)

| File | Section | Language | Notes |
|---|---|---|---|
| [`9.1-shacl-fundamentals.ttl`](ch09-validation-and-reasoning-with-shacl/9.1-shacl-fundamentals.ttl) | 9.1 | Turtle | Fragment |
| [`9.3-rules.rq`](ch09-validation-and-reasoning-with-shacl/9.3-rules.rq) | 9.3 | SPARQL |  |
| [`9.4-testing-an-ontology.rq`](ch09-validation-and-reasoning-with-shacl/9.4-testing-an-ontology.rq) | 9.4 | SPARQL |  |
| [`9.5-hands-on-the-northwind-shacl-suite.ttl`](ch09-validation-and-reasoning-with-shacl/9.5-hands-on-the-northwind-shacl-suite.ttl) | 9.5 | Turtle | Fragment |

## Chapter 10 — Mapping enterprise data to the ontology

Runnable code: [`northwind-knowledge-graph/ch10-mapping/`](../northwind-knowledge-graph/ch10-mapping/)

| File | Section | Language | Notes |
|---|---|---|---|
| [`10.2-r2rml-and-rml-mappings-1.ttl`](ch10-mapping-enterprise-data-to-the-ontology/10.2-r2rml-and-rml-mappings-1.ttl) | 10.2 | Turtle | Fragment |
| [`10.2-r2rml-and-rml-mappings-2.ttl`](ch10-mapping-enterprise-data-to-the-ontology/10.2-r2rml-and-rml-mappings-2.ttl) | 10.2 | Turtle | Fragment |
| [`10.3-mapping-property-graphs-from-lakehouse-tables-1.sql`](ch10-mapping-enterprise-data-to-the-ontology/10.3-mapping-property-graphs-from-lakehouse-tables-1.sql) | 10.3 | SQL |  |
| [`10.3-mapping-property-graphs-from-lakehouse-tables-2.sql`](ch10-mapping-enterprise-data-to-the-ontology/10.3-mapping-property-graphs-from-lakehouse-tables-2.sql) | 10.3 | SQL |  |
| [`10.5-hands-on-mapping-northwind-s-erp-and-crm-data-1.py`](ch10-mapping-enterprise-data-to-the-ontology/10.5-hands-on-mapping-northwind-s-erp-and-crm-data-1.py) | 10.5 | Python |  |
| [`10.5-hands-on-mapping-northwind-s-erp-and-crm-data-2.txt`](ch10-mapping-enterprise-data-to-the-ontology/10.5-hands-on-mapping-northwind-s-erp-and-crm-data-2.txt) | 10.5 | Text / output |  |

## Chapter 11 — Entity resolution and master identity

Runnable code: [`northwind-knowledge-graph/ch11-entity-resolution/`](../northwind-knowledge-graph/ch11-entity-resolution/)

| File | Section | Language | Notes |
|---|---|---|---|
| [`11.3-golden-records-survivorship-rules-and-iri.ttl`](ch11-entity-resolution-and-master-identity/11.3-golden-records-survivorship-rules-and-iri.ttl) | 11.3 | Turtle | Fragment |
| [`11.5-hands-on-resolving-duplicate-customers.rq`](ch11-entity-resolution-and-master-identity/11.5-hands-on-resolving-duplicate-customers.rq) | 11.5 | SPARQL | Fragment |

## Chapter 12 — Extracting knowledge from documents with LLMs

Runnable code: [`northwind-knowledge-graph/ch12-document-extraction/`](../northwind-knowledge-graph/ch12-document-extraction/)

| File | Section | Language | Notes |
|---|---|---|---|
| [`12.2-prompt-and-schema-design-for-reliable.json`](ch12-extracting-knowledge-from-documents/12.2-prompt-and-schema-design-for-reliable.json) | 12.2 | JSON | Fragment |
| [`12.3-confidence-scores-human-review-and-provenance.ttl`](ch12-extracting-knowledge-from-documents/12.3-confidence-scores-human-review-and-provenance.ttl) | 12.3 | Turtle | Fragment |
| [`12.4-keeping-extracted-data-separate-from-system.rq`](ch12-extracting-knowledge-from-documents/12.4-keeping-extracted-data-separate-from-system.rq) | 12.4 | SPARQL | Fragment |

## Chapter 14 — Querying and serving the knowledge graph

Runnable code: [`northwind-knowledge-graph/ch14-querying/`](../northwind-knowledge-graph/ch14-querying/)

| File | Section | Language | Notes |
|---|---|---|---|
| [`14.1-sparql-in-depth-1.rq`](ch14-querying-and-serving-the-knowledge-graph/14.1-sparql-in-depth-1.rq) | 14.1 | SPARQL | Fragment |
| [`14.1-sparql-in-depth-2.rq`](ch14-querying-and-serving-the-knowledge-graph/14.1-sparql-in-depth-2.rq) | 14.1 | SPARQL | Fragment |
| [`14.2-cypher-and-gql-for-traversal-heavy-questions-1.cypher`](ch14-querying-and-serving-the-knowledge-graph/14.2-cypher-and-gql-for-traversal-heavy-questions-1.cypher) | 14.2 | Cypher | Not run (no property-graph engine in the test setup) |
| [`14.2-cypher-and-gql-for-traversal-heavy-questions-2.gql`](ch14-querying-and-serving-the-knowledge-graph/14.2-cypher-and-gql-for-traversal-heavy-questions-2.gql) | 14.2 | GQL | Not run (no property-graph engine in the test setup) |
| [`14.2-cypher-and-gql-for-traversal-heavy-questions-3.cypher`](ch14-querying-and-serving-the-knowledge-graph/14.2-cypher-and-gql-for-traversal-heavy-questions-3.cypher) | 14.2 | Cypher | Not run (no property-graph engine in the test setup) |

## Chapter 15 — GraphRAG: grounding LLMs in enterprise knowledge

Runnable code: [`northwind-knowledge-graph/ch15-graphrag/`](../northwind-knowledge-graph/ch15-graphrag/)

| File | Section | Language | Notes |
|---|---|---|---|
| [`15.3-text-to-sparql-and-text-to-cypher.txt`](ch15-graphrag-grounding-llms-in-enterprise/15.3-text-to-sparql-and-text-to-cypher.txt) | 15.3 | Text / output |  |

## Chapter 16 — Ontology-driven AI agents

Runnable code: [`northwind-knowledge-graph/ch16-supplier-risk-agent/`](../northwind-knowledge-graph/ch16-supplier-risk-agent/)

| File | Section | Language | Notes |
|---|---|---|---|
| [`16.1-the-ontology-as-the-agent-s-world-model.ttl`](ch16-ontology-driven-ai-agents/16.1-the-ontology-as-the-agent-s-world-model.ttl) | 16.1 | Turtle | Fragment |
| [`16.2-exposing-the-graph-through-mcp.py`](ch16-ontology-driven-ai-agents/16.2-exposing-the-graph-through-mcp.py) | 16.2 | Python |  |
| [`16.3-actions-and-write-back-1.ttl`](ch16-ontology-driven-ai-agents/16.3-actions-and-write-back-1.ttl) | 16.3 | Turtle | Fragment |
| [`16.3-actions-and-write-back-2.ttl`](ch16-ontology-driven-ai-agents/16.3-actions-and-write-back-2.ttl) | 16.3 | Turtle | Fragment |

## Chapter 17 — Using LLMs to build and maintain ontologies

Runnable code: [`northwind-knowledge-graph/ch17-ontology-copilot/`](../northwind-knowledge-graph/ch17-ontology-copilot/)

| File | Section | Language | Notes |
|---|---|---|---|
| [`17.1-drafting-classes-and-definitions-from-documents.json`](ch17-using-llms-to-build-and-maintain/17.1-drafting-classes-and-definitions-from-documents.json) | 17.1 | JSON |  |

## Chapter 18 — Trust, security and explainability for AI on graphs

Runnable code: [`northwind-knowledge-graph/ch18-policy-aware-retrieval/`](../northwind-knowledge-graph/ch18-policy-aware-retrieval/)

| File | Section | Language | Notes |
|---|---|---|---|
| [`18.1-access-control-on-graphs.ttl`](ch18-trust-security-and-explainability/18.1-access-control-on-graphs.ttl) | 18.1 | Turtle | Fragment |
| [`18.3-explaining-ai-answers-with-graph-paths.txt`](ch18-trust-security-and-explainability/18.3-explaining-ai-answers-with-graph-paths.txt) | 18.3 | Text / output |  |

## Chapter 19 — Ontology governance and operating model

Runnable code: [`northwind-knowledge-graph/ch19-governance/`](../northwind-knowledge-graph/ch19-governance/)

| File | Section | Language | Notes |
|---|---|---|---|
| [`19.3-change-requests-review-boards-and-decision.md`](ch19-ontology-governance-and-operating-model/19.3-change-requests-review-boards-and-decision.md) | 19.3 | Markdown |  |
| [`19.4-linking-the-ontology-to-the-data-catalog.yaml`](ch19-ontology-governance-and-operating-model/19.4-linking-the-ontology-to-the-data-catalog.yaml) | 19.4 | YAML |  |

## Chapter 20 — OntologyOps: versioning, CI/CD and lifecycle

Runnable code: [`northwind-knowledge-graph/ch20-ontologyops/`](../northwind-knowledge-graph/ch20-ontologyops/)

| File | Section | Language | Notes |
|---|---|---|---|
| [`20.1-ontologies-as-code-git-branching-and-semantic-1.txt`](ch20-ontologyops-versioning-ci-cd/20.1-ontologies-as-code-git-branching-and-semantic-1.txt) | 20.1 | Text / output |  |
| [`20.1-ontologies-as-code-git-branching-and-semantic-2.ttl`](ch20-ontologyops-versioning-ci-cd/20.1-ontologies-as-code-git-branching-and-semantic-2.ttl) | 20.1 | Turtle | Fragment |
| [`20.3-deprecation-and-migration-without-breaking.ttl`](ch20-ontologyops-versioning-ci-cd/20.3-deprecation-and-migration-without-breaking.ttl) | 20.3 | Turtle | Fragment |
| [`20.5-hands-on-a-ci-cd-pipeline-for-the-northwind-1.txt`](ch20-ontologyops-versioning-ci-cd/20.5-hands-on-a-ci-cd-pipeline-for-the-northwind-1.txt) | 20.5 | Text / output |  |
| [`20.5-hands-on-a-ci-cd-pipeline-for-the-northwind-2.txt`](ch20-ontologyops-versioning-ci-cd/20.5-hands-on-a-ci-cd-pipeline-for-the-northwind-2.txt) | 20.5 | Text / output |  |

## Chapter 21 — Performance and scale

Runnable code: [`northwind-knowledge-graph/ch21-performance/`](../northwind-knowledge-graph/ch21-performance/)

| File | Section | Language | Notes |
|---|---|---|---|
| [`21.3-caching-indexing-and-read-replicas.py`](ch21-performance-and-scale/21.3-caching-indexing-and-read-replicas.py) | 21.3 | Python |  |
| [`21.6-hands-on-benchmarking-the-northwind-graph-at-1.sh`](ch21-performance-and-scale/21.6-hands-on-benchmarking-the-northwind-graph-at-1.sh) | 21.6 | Shell |  |
| [`21.6-hands-on-benchmarking-the-northwind-graph-at-2.py`](ch21-performance-and-scale/21.6-hands-on-benchmarking-the-northwind-graph-at-2.py) | 21.6 | Python |  |

## Chapter 22 — Measuring value and scaling the programme

Runnable code: [`northwind-knowledge-graph/ch22-value/`](../northwind-knowledge-graph/ch22-value/)

| File | Section | Language | Notes |
|---|---|---|---|
| [`22.6-hands-on-northwind-s-value-scorecard-1.sh`](ch22-measuring-value-and-scaling/22.6-hands-on-northwind-s-value-scorecard-1.sh) | 22.6 | Shell |  |
| [`22.6-hands-on-northwind-s-value-scorecard-2.py`](ch22-measuring-value-and-scaling/22.6-hands-on-northwind-s-value-scorecard-2.py) | 22.6 | Python |  |
| [`22.6-hands-on-northwind-s-value-scorecard-3.sh`](ch22-measuring-value-and-scaling/22.6-hands-on-northwind-s-value-scorecard-3.sh) | 22.6 | Shell |  |

## Appendix B — Query cheat sheets

| File | Section | Language | Notes |
|---|---|---|---|
| [`B.1-find-things-of-a-type-1.rq`](appendix-b-query-cheat-sheets/B.1-find-things-of-a-type-1.rq) | B.1 | SPARQL | Fragment |
| [`B.1-find-things-of-a-type-2.cypher`](appendix-b-query-cheat-sheets/B.1-find-things-of-a-type-2.cypher) | B.1 | Cypher | Not run (no property-graph engine in the test setup) |
| [`B.1-find-things-of-a-type-3.gql`](appendix-b-query-cheat-sheets/B.1-find-things-of-a-type-3.gql) | B.1 | GQL | Not run (no property-graph engine in the test setup) |
| [`B.2-filter-on-a-value-1.rq`](appendix-b-query-cheat-sheets/B.2-filter-on-a-value-1.rq) | B.2 | SPARQL | Fragment |
| [`B.2-filter-on-a-value-2.cypher`](appendix-b-query-cheat-sheets/B.2-filter-on-a-value-2.cypher) | B.2 | Cypher | Not run (no property-graph engine in the test setup) |
| [`B.2-filter-on-a-value-3.gql`](appendix-b-query-cheat-sheets/B.2-filter-on-a-value-3.gql) | B.2 | GQL | Not run (no property-graph engine in the test setup) |
| [`B.3-follow-a-relationship-1.rq`](appendix-b-query-cheat-sheets/B.3-follow-a-relationship-1.rq) | B.3 | SPARQL | Fragment |
| [`B.3-follow-a-relationship-2.cypher`](appendix-b-query-cheat-sheets/B.3-follow-a-relationship-2.cypher) | B.3 | Cypher | Not run (no property-graph engine in the test setup) |
| [`B.3-follow-a-relationship-3.gql`](appendix-b-query-cheat-sheets/B.3-follow-a-relationship-3.gql) | B.3 | GQL | Not run (no property-graph engine in the test setup) |
| [`B.4-optional-data-1.rq`](appendix-b-query-cheat-sheets/B.4-optional-data-1.rq) | B.4 | SPARQL | Fragment |
| [`B.4-optional-data-2.cypher`](appendix-b-query-cheat-sheets/B.4-optional-data-2.cypher) | B.4 | Cypher | Not run (no property-graph engine in the test setup) |
| [`B.4-optional-data-3.gql`](appendix-b-query-cheat-sheets/B.4-optional-data-3.gql) | B.4 | GQL | Not run (no property-graph engine in the test setup) |
| [`B.5-count-and-group-1.rq`](appendix-b-query-cheat-sheets/B.5-count-and-group-1.rq) | B.5 | SPARQL | Fragment |
| [`B.5-count-and-group-2.cypher`](appendix-b-query-cheat-sheets/B.5-count-and-group-2.cypher) | B.5 | Cypher | Not run (no property-graph engine in the test setup) |
| [`B.5-count-and-group-3.gql`](appendix-b-query-cheat-sheets/B.5-count-and-group-3.gql) | B.5 | GQL | Not run (no property-graph engine in the test setup) |
| [`B.6-any-number-of-hops-1.rq`](appendix-b-query-cheat-sheets/B.6-any-number-of-hops-1.rq) | B.6 | SPARQL | Fragment |
| [`B.6-any-number-of-hops-2.cypher`](appendix-b-query-cheat-sheets/B.6-any-number-of-hops-2.cypher) | B.6 | Cypher | Not run (no property-graph engine in the test setup) |
| [`B.6-any-number-of-hops-3.gql`](appendix-b-query-cheat-sheets/B.6-any-number-of-hops-3.gql) | B.6 | GQL | Not run (no property-graph engine in the test setup) |
| [`B.7-return-the-path-itself-1.cypher`](appendix-b-query-cheat-sheets/B.7-return-the-path-itself-1.cypher) | B.7 | Cypher | Not run (no property-graph engine in the test setup) |
| [`B.7-return-the-path-itself-2.gql`](appendix-b-query-cheat-sheets/B.7-return-the-path-itself-2.gql) | B.7 | GQL | Not run (no property-graph engine in the test setup) |
| [`B.8-things-that-do-not-exist-1.rq`](appendix-b-query-cheat-sheets/B.8-things-that-do-not-exist-1.rq) | B.8 | SPARQL | Fragment |
| [`B.8-things-that-do-not-exist-2.cypher`](appendix-b-query-cheat-sheets/B.8-things-that-do-not-exist-2.cypher) | B.8 | Cypher | Not run (no property-graph engine in the test setup) |
| [`B.8-things-that-do-not-exist-3.gql`](appendix-b-query-cheat-sheets/B.8-things-that-do-not-exist-3.gql) | B.8 | GQL | Not run (no property-graph engine in the test setup) |
| [`B.9-labels-in-a-language.rq`](appendix-b-query-cheat-sheets/B.9-labels-in-a-language.rq) | B.9 | SPARQL | Fragment |
| [`B.10-build-new-triples-or-edges-1.rq`](appendix-b-query-cheat-sheets/B.10-build-new-triples-or-edges-1.rq) | B.10 | SPARQL | Fragment |
| [`B.10-build-new-triples-or-edges-2.cypher`](appendix-b-query-cheat-sheets/B.10-build-new-triples-or-edges-2.cypher) | B.10 | Cypher | Not run (no property-graph engine in the test setup) |
| [`B.10-build-new-triples-or-edges-3.gql`](appendix-b-query-cheat-sheets/B.10-build-new-triples-or-edges-3.gql) | B.10 | GQL | Not run (no property-graph engine in the test setup) |
| [`B.11-query-a-named-graph.rq`](appendix-b-query-cheat-sheets/B.11-query-a-named-graph.rq) | B.11 | SPARQL | Fragment |
