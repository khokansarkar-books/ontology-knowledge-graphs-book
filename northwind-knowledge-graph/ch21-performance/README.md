# Chapter 21 — Performance and scale (companion files)

    pip install pyoxigraph pyshacl
    python bench.py 20000 200000 1000000   # generate, load, materialise, time 5 queries (~2 min, ~1 GB disk at 1M)
    python incremental.py                  # full vs focus-node SHACL validation
    python cache.py                        # version-keyed query cache: miss, hit, invalidate
    python cost.py                         # monthly cost of four Neptune deployments

results-*.json hold the numbers printed in the chapter (2-vCPU workspace, December 2026).
cost.py uses list prices checked in December 2026; re-check them before you rely on the model.
