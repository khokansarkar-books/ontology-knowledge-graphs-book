"""The approval desk: people decide pending requests. Not exposed to agents."""
from kg_core import KG, short, NW
from rdflib.namespace import RDF

kg = KG()
decisions = [
    ("req:20261218-003", "Lena Berg", "Category manager", "approve",
     "Agreed. Ask Acme to put order 118790 first in the queue after relining."),
    ("req:20261218-004", "Tomas Holm", "Head of supply chain", "decline",
     "Castwell is an Acme Holdings company and its agreement ends on 31 December. "
     "Hold the switch; qualify a second impeller supplier outside the group first."),
]
for d in decisions:
    print(kg.decide(*d))

print("\nAction log (graph <.../graph/agent-actions>):")
for req in sorted(set(kg.actions.subjects(RDF.type, NW.ActionRequest))):
    g = kg.actions
    print(f"  {short(req)}  {short(g.value(req, NW.actionType)):26} {short(g.value(req, NW.target)):18} -> {g.value(req, NW.status)}")
print(f"\n{len(kg.actions)} triples in the action log")
