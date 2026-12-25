# Northwind ontology repository (Chapter 20 companion)

Layout: ontology/ (modules and header), shapes/, data/ (sample data), cq/ (competency questions),
governance/ (change requests, glossary, contracts, baseline), ci/ (pipeline), monitoring/, .github/workflows/.

Requires Python 3.11+: pip install rdflib pyshacl pyyaml jsonschema

  python ci/ci.py                # the pipeline: 7 stages
  python monitoring/monitor.py   # freshness, quality and usage
  git log --oneline --graph      # v0.5.0 -> v0.5.1 (PR 1) -> v0.6.0 (PR 2)

To replay the failing run of PR 2: git checkout ed4de73 (the commit that removed nw:openedOn) and run ci/ci.py.
