# Chapter 16 — Ontology-driven AI agents — listing from Section 16.2, as printed in the book.
READ  = ToolAnnotations(readOnlyHint=True, openWorldHint=False)
WRITE = ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=False)
server = MCPServer("northwind-kg", instructions=(
    "Identify entities with find_entity before using them. Changes are made only by "
    "proposing an action from describe_action_types; cite graph IRIs as evidence."))

@server.tool(annotations=READ)
def supplier_exposure(supplier_role: str) -> dict:
    """For a supplier role: parts it supplies, products they go into, open orders
    and customers affected, and alternative agreements in force today."""
    return kg.supplier_exposure(supplier_role)

@server.tool(annotations=WRITE)
def propose_action(action_type: str, target: str, rationale: str,
                   evidence: list[str], parameters: dict[str, str] | None = None) -> dict:
    """Request an action from the catalogue. The server checks permissions, target
    type, evidence and SHACL preconditions. Status: executed, pending_approval or rejected."""
    return kg.propose(PRINCIPAL, action_type, target, rationale, evidence, parameters)
