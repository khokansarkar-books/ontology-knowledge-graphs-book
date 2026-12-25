# Chapter 16 companion files: supplier-risk agent with an MCP knowledge-graph server

Requires Python 3.11+: pip install "mcp>=2.3" rdflib pyshacl

| File | What it is |
|---|---|
| northwind-demo.ttl, northwind-vocabulary-v0.3.ttl | The Chapter 14 demo graph and vocabulary |
| action-catalogue.ttl | Action catalogue v0.4: new record-supplier-risk action, approvers, agent permissions |
| action-shapes.ttl | SHACL shapes: structure of every request, risk rules, switch-supplier preconditions |
| kg_core.py | Graph, read tools, and the action pipeline (checks, execute, approval) |
| kg_server.py | MCP server: five tools and one resource (MCP Python SDK 2.x, stdio) |
| event.txt | The supplier email that starts the exercise |
| agent-plan.json | Recorded model decisions: tool calls and stated reasons (replace with a live model loop) |
| agent.py | Runs the agent's steps through a real MCP client against kg_server.py |
| approvals.py | The approval desk: two human decisions, outside the agent's reach |
| test_guards.py | 14 guard tests |
| agent-actions.trig, trace.json | Output of the last run |

Run, in order:
  python agent.py        # 8 steps: 1 executed, 1 rejected by precondition, 1 refused update, 2 pending
  python approvals.py    # one approved, one declined; prints the action log
  python test_guards.py  # expect 14/14 passed

The exercise date is fixed at 18 December 2026 (env NW_AS_OF). Delete agent-actions.trig to start again.
