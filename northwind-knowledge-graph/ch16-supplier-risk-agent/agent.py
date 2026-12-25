"""Replay the supplier-risk agent's recorded decisions through the MCP server over stdio."""
import asyncio, json, sys
from pathlib import Path
from mcp import Client, StdioServerParameters

HERE = Path(__file__).parent

async def main():
    plan = json.loads((HERE / "agent-plan.json").read_text())
    params = StdioServerParameters(command=sys.executable, args=[str(HERE / "kg_server.py")], cwd=str(HERE),
                                   env={"NW_AGENT_ID": "agent:supplier-risk-agent", "NW_AS_OF": "2026-12-18"})
    trace = []
    async with Client(params) as c:
        tools = (await c.list_tools()).tools
        print("Tools offered:", ", ".join(f"{t.name}{' (read-only)' if t.annotations and t.annotations.read_only_hint else ''}" for t in tools))
        for i, step in enumerate(plan["steps"], 1):
            r = await c.call_tool(step["tool"], step["args"])
            out = r.structured_content
            if out is None:
                items = [json.loads(x.text) for x in r.content]
                out = items[0] if len(items) == 1 and not isinstance(items[0], list) else items
            if isinstance(out, dict) and set(out) == {"result"}: out = out["result"]
            trace.append({"step": i, "tool": step["tool"], "why": step["why"], "args": step["args"], "result": out})
            brief = out
            if step["tool"] == "propose_action":
                brief = {k: out[k] for k in ("request", "status", "problems", "warnings", "approver")}
            elif step["tool"] == "run_query":
                brief = out
            elif step["tool"] == "supplier_exposure":
                brief = {p["part"]: {"open_orders": [o["order"] for o in p["open_orders"]],
                                     "alternatives": [a["agreement"] for a in p["alternatives_in_force"]]} for p in out["parts"]}
            elif step["tool"] == "describe_action_types":
                brief = [f'{a["action_type"]} -> {a["requires_approval_by"]}{"" if a["agent_may_perform"] else " (people only)"}' for a in out]
            elif step["tool"] == "find_entity":
                brief = [(e["iri"], e["label"], [r["role"] for r in e["roles"]]) for e in out]
            print(f"\n[{i}] {step['tool']}  -- {step['why']}\n    {json.dumps(brief)}")
    (HERE / "trace.json").write_text(json.dumps(trace, indent=2))

if __name__ == "__main__":
    asyncio.run(main())
