"""MCP server exposing the Northwind knowledge graph to agents (Chapter 16).

Run: python kg_server.py            (stdio transport; set NW_AGENT_ID to the calling agent's identity)
Read tools are marked read-only. propose_action writes a request, never a business record.
There is deliberately no approval tool here: approvals happen in approvals.py, outside the agent's reach.
"""
import os
from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations
from kg_core import KG

PRINCIPAL = os.environ.get("NW_AGENT_ID", "agent:supplier-risk-agent")
kg = KG()
READ = ToolAnnotations(readOnlyHint=True, openWorldHint=False)
WRITE = ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=False)

server = MCPServer(
    "northwind-kg",
    instructions=("Northwind enterprise knowledge graph. Identify entities with find_entity before using them. "
                  "Changes are made only by proposing an action from describe_action_types; cite graph IRIs as evidence."),
)

@server.tool(annotations=READ)
def find_entity(name: str) -> list[dict]:
    """Find organisations, parts, pumps, orders or agreements by name. Returns IRIs, types and roles."""
    return kg.find_entity(name)

@server.tool(annotations=READ)
def describe_action_types() -> list[dict]:
    """List the actions the ontology defines: what each applies to, its parameters, preconditions and approver."""
    return kg.describe_action_types()

@server.tool(annotations=READ)
def supplier_exposure(supplier_role: str) -> dict:
    """For a supplier role (e.g. role:supp-NWP-000003): parts it supplies, products they go into,
    open orders and customers affected, and alternative agreements in force today."""
    return kg.supplier_exposure(supplier_role)

@server.tool(annotations=READ)
def run_query(sparql: str) -> dict:
    """Run a read-only SPARQL SELECT or ASK over the graph. Updates are rejected."""
    return kg.run_query(sparql)

@server.tool(annotations=WRITE)
def propose_action(action_type: str, target: str, rationale: str, evidence: list[str],
                   parameters: dict[str, str] | None = None) -> dict:
    """Request an action from the catalogue. The server checks permissions, target type, evidence and
    SHACL preconditions. Result status: executed, pending_approval or rejected (with reasons)."""
    return kg.propose(PRINCIPAL, action_type, target, rationale, evidence, parameters)

@server.resource("northwind://ontology/action-catalogue")
def action_catalogue() -> str:
    """The action catalogue in Turtle."""
    return open(os.path.join(os.path.dirname(__file__), "action-catalogue.ttl")).read()

if __name__ == "__main__":
    server.run()
