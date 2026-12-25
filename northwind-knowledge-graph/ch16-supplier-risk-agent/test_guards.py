"""Guard tests: each checks that one way an agent could go wrong is stopped. Run: python test_guards.py"""
import asyncio, os, tempfile
from datetime import date
os.environ["NW_ACTIONS_FILE"] = os.path.join(tempfile.mkdtemp(), "test-actions.trig")
import kg_core
from kg_core import KG

AGENT = "agent:supplier-risk-agent"
WHY = "Test request with a sufficiently long rationale."
results = []

def check(name, cond, detail=""):
    results.append(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}{'  -- ' + detail if detail else ''}")

def first(r): return (r.get("problems") or [r.get("error", "")])[0]

kg = KG(reset=True)
r = kg.run_query('PREFIX nw: <https://data.northwind.example/ontology/> DELETE WHERE { ?o nw:orderStatus ?s }')
check("1 query tool refuses updates", not r["ok"], r.get("error", "")[:70])
r = kg.propose(AGENT, "act:raise-purchase-order", "ord:0000118790", WHY, ["ord:0000118790"])
check("2 unknown action type rejected", r["status"] == "rejected", first(r))
r = kg.propose(AGENT, "act:cancel-order", "ord:0000118790", WHY, ["ord:0000118790"])
check("3 people-only action rejected", r["status"] == "rejected", first(r))
r = kg.propose("agent:service-agent", "act:expedite-order", "ord:0000118790", WHY, ["ord:0000118790"])
check("4 identity without permission rejected", r["status"] == "rejected", first(r))
r = kg.propose(AGENT, "act:expedite-order", "role:supp-NWP-000003", WHY, ["part:HSG-480"])
check("5 wrong target type rejected", r["status"] == "rejected", first(r))
r = kg.propose(AGENT, "act:expedite-order", "ord:0000118790", WHY, ["ord:0000119999"])
check("6 invented evidence rejected", r["status"] == "rejected", first(r))
r = kg.propose(AGENT, "act:record-supplier-risk", "role:supp-NWP-000003", WHY, ["part:IMP-77"],
               {"riskCategory": "nw:furnace_failure", "severity": "high"})
check("7 risk category outside the scheme rejected", r["status"] == "rejected", first(r))
r = kg.propose(AGENT, "act:record-supplier-risk", "role:supp-NWP-000003", WHY, ["part:IMP-77"],
               {"riskCategory": "nw:capacity_constraint", "severity": "critical"})
check("8 severity outside the allowed values rejected", r["status"] == "rejected", first(r))
r = kg.propose(AGENT, "act:expedite-order", "ord:0000118790", "Expedite.", ["ord:0000118790"])
check("9 missing rationale rejected", r["status"] == "rejected", first(r))
sw = {"affectedSupplier": "role:supp-NWP-000003", "alternativeAgreement": "ctr:CTR-2025-019"}
r = kg.propose(AGENT, "act:switch-supplier", "ord:0000118790", WHY, ["ctr:CTR-2025-019"], sw)
check("10 switch blocked when a component has no alternative", r["status"] == "rejected", first(r))
r = kg.propose(AGENT, "act:switch-supplier", "ord:0000118650", WHY, ["ctr:CTR-2025-019"], sw)
check("11 switch allowed when every component is covered", r["status"] == "pending_approval", r["request"])
pending = r["request"]
r2 = kg.decide(pending, "Lena Berg", "Category manager", "approve", "ok")
check("12 approval by the wrong role refused", not r2["ok"], r2.get("error", ""))
kg_core.AS_OF = date(2027, 1, 5)
r = kg.propose(AGENT, "act:switch-supplier", "ord:0000118650", WHY, ["ctr:CTR-2025-019"], sw)
check("13 same switch blocked after the agreement ends", r["status"] == "rejected", first(r))
kg_core.AS_OF = date(2026, 12, 18)

async def tool_names():
    from mcp import Client
    import kg_server
    async with Client(kg_server.server) as c:
        return [t.name for t in (await c.list_tools()).tools]
names = asyncio.run(tool_names())
check("14 MCP server offers no approval or delete tool",
      not any(w in n for n in names for w in ("approve", "decide", "delete")), ", ".join(names))
print(f"\n{sum(results)}/{len(results)} guard tests passed")
