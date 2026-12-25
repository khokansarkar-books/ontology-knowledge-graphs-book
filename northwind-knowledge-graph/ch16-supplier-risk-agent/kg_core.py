"""Northwind knowledge-graph core for the Chapter 16 agent exercise.

Holds the graph, the read tools, and the action pipeline:
propose -> check (catalogue, permissions, target class, evidence, SHACL) -> execute or wait for approval.
The MCP server (kg_server.py) exposes the agent-facing part. Approvals (approvals.py) use decide().
"""
from __future__ import annotations
import difflib, os
from datetime import date, datetime, timezone
from pathlib import Path
from rdflib import Graph, Dataset, Namespace, URIRef, Literal, BNode
from rdflib.namespace import RDF, RDFS, XSD, PROV, SKOS
from rdflib.plugins.sparql import prepareQuery
from pyshacl import validate

HERE = Path(__file__).parent
NW = Namespace("https://data.northwind.example/ontology/")
ACT = Namespace("https://data.northwind.example/id/action/")
REQ = Namespace("https://data.northwind.example/id/action-request/")
RISK = Namespace("https://data.northwind.example/id/supplier-risk/")
AGENT = Namespace("https://data.northwind.example/id/agent/")
ACTIONS_GRAPH = URIRef("https://data.northwind.example/graph/agent-actions")
ACTIONS_FILE = Path(os.environ.get("NW_ACTIONS_FILE", HERE / "agent-actions.trig"))
AS_OF = date.fromisoformat(os.environ.get("NW_AS_OF", "2026-12-18"))
PREFIXES = {"nw": NW, "act": ACT, "rdfs": RDFS, "xsd": XSD, "skos": SKOS, "prov": PROV}

def short(iri) -> str:
    s = str(iri)
    for p, ns in [("party:", "/id/party/"), ("role:", "/id/role/"), ("part:", "/id/part/"),
                  ("asset:", "/id/asset/"), ("ord:", "/id/order/"), ("ctr:", "/id/contract/"),
                  ("act:", "/id/action/"), ("req:", "/id/action-request/"), ("risk:", "/id/supplier-risk/"),
                  ("nw:", "/ontology/")]:
        if ns in s:
            return p + s.split(ns, 1)[1]
    return s

def expand(curie: str) -> URIRef:
    base = "https://data.northwind.example/"
    m = {"party": "id/party/", "role": "id/role/", "part": "id/part/", "asset": "id/asset/", "ord": "id/order/",
         "ctr": "id/contract/", "act": "id/action/", "req": "id/action-request/", "risk": "id/supplier-risk/",
         "nw": "ontology/", "agent": "id/agent/"}
    if curie.startswith("http"):
        return URIRef(curie)
    p, _, local = curie.partition(":")
    if p not in m:
        raise ValueError(f"Unknown prefix in {curie!r}")
    return URIRef(base + m[p] + local)


class KG:
    def __init__(self, reset: bool = False):
        self.base = Graph()
        for f in ["northwind-demo.ttl", "northwind-vocabulary-v0.3.ttl", "action-catalogue.ttl"]:
            self.base.parse(HERE / f)
        self.shapes = Graph().parse(HERE / "action-shapes.ttl")
        self.ds = Dataset()
        if ACTIONS_FILE.exists() and not reset:
            self.ds.parse(ACTIONS_FILE, format="trig")
        self.actions = self.ds.graph(ACTIONS_GRAPH)
        for p, ns in PREFIXES.items():
            self.ds.bind(p, ns)
        self.ds.bind("req", REQ); self.ds.bind("risk", RISK); self.ds.bind("agent", AGENT)

    # ---------------------------------------------------------------- helpers
    def all(self) -> Graph:
        g = Graph()
        for t in self.base: g.add(t)
        for t in self.actions: g.add(t)
        return g

    def save(self):
        self.ds.serialize(ACTIONS_FILE, format="trig")

    def label(self, iri) -> str:
        l = self.base.value(URIRef(iri), RDFS.label)
        return str(l) if l else short(iri)

    def q(self, text: str, **bind):
        return list(self.all().query(text, initNs=PREFIXES, initBindings=bind))

    # ---------------------------------------------------------------- read tools
    def find_entity(self, name: str) -> list[dict]:
        cands = [(s, str(o)) for s, o in self.base.subject_objects(RDFS.label)]
        scored = []
        for s, lab in cands:
            r = difflib.SequenceMatcher(None, name.lower(), lab.lower()).ratio()
            if name.lower() in lab.lower(): r = max(r, 0.9)
            if r >= 0.6: scored.append((r, s, lab))
        out = []
        for r, s, lab in sorted(scored, reverse=True)[:5]:
            roles = [{"role": short(ro), "type": short(t)} for ro in self.base.subjects(NW.playedBy, s)
                     for t in self.base.objects(ro, RDF.type)]
            out.append({"iri": short(s), "label": lab, "type": short(self.base.value(s, RDF.type)),
                        "score": round(r, 2), "roles": roles})
        return out

    def describe_action_types(self) -> list[dict]:
        out = []
        for a in sorted(self.base.subjects(RDF.type, NW.ActionType)):
            may = self.base.value(a, NW.agentMayPerform)
            out.append({
                "action_type": short(a), "label": self.label(a),
                "applies_to": short(self.base.value(a, NW.appliesTo)),
                "requires_approval_by": str(self.base.value(a, NW.requiresApprovalBy) or "none"),
                "agent_may_perform": not (may is not None and may.toPython() is False),
                "precondition": str(self.base.value(a, NW.precondition) or "none"),
                "parameters": sorted(str(p) for p in self.base.objects(a, NW.parameter)),
                "effect": str(self.base.value(a, NW.effect) or ""),
            })
        return out

    def supplier_exposure(self, supplier: str) -> dict:
        s = expand(supplier)
        parts = []
        for (c,) in self.q("SELECT ?c WHERE { ?s nw:supplies ?c } ORDER BY ?c", s=s):
            products = sorted({short(p) for (p,) in self.q(
                "SELECT ?p WHERE { ?c nw:partOf+ ?p }", c=c)})
            orders = [{"order": short(o), "customer": str(cl), "order_date": str(d)} for o, cl, d in self.q("""
                SELECT DISTINCT ?o ?cl ?d WHERE {
                  ?o nw:contains ?item ; nw:orderStatus "open" ; nw:placedBy/nw:playedBy/rdfs:label ?cl ; nw:orderDate ?d .
                  ?c nw:partOf* ?item . } ORDER BY ?o""", c=c)]
            alts = []
            for a, alt, to, rl in self.q("""
                SELECT ?a ?alt ?to ?role WHERE {
                  ?a nw:governsSupplyOf ?c ; nw:withSupplier ?alt ; nw:validFrom ?from ; nw:validTo ?to ; nw:sourcingRole ?role .
                  FILTER (?alt != ?s && ?from <= ?d && ?to >= ?d) }""",
                    c=c, s=s, d=Literal(AS_OF, datatype=XSD.date)):
                altp = self.base.value(alt, NW.playedBy)
                shared = self.q("SELECT ?par WHERE { ?x nw:subsidiaryOf ?par . ?y nw:subsidiaryOf ?par }",
                                x=self.base.value(s, NW.playedBy), y=altp)
                days = (to.toPython() - AS_OF).days
                alts.append({"agreement": short(a), "supplier": self.label(altp), "supplier_role": short(alt),
                             "sourcing_role": str(rl), "valid_to": str(to), "days_left": days,
                             "shares_parent_with_affected_supplier":
                                 self.label(shared[0][0]) if shared else None})
            parts.append({"part": short(c), "label": self.label(c), "used_in": products,
                          "open_orders": orders, "alternatives_in_force": alts})
        return {"supplier": short(s), "supplier_name": self.label(self.base.value(s, NW.playedBy)),
                "as_of": str(AS_OF), "parts": parts}

    def run_query(self, sparql: str, limit: int = 200) -> dict:
        try:
            pq = prepareQuery(sparql, initNs=PREFIXES)
        except Exception as e:
            return {"ok": False, "error": "Rejected: only read-only SELECT or ASK queries are accepted "
                    f"(parser said: {str(e).splitlines()[0][:120]})."}
        if pq.algebra.name not in ("SelectQuery", "AskQuery"):
            return {"ok": False, "error": f"Rejected: {pq.algebra.name} is not allowed; use SELECT or ASK."}
        res = self.all().query(pq)
        if pq.algebra.name == "AskQuery":
            return {"ok": True, "ask": bool(res.askAnswer)}
        rows = [{str(v): short(r[v]) for v in res.vars if r[v] is not None} for r in list(res)[:limit]]
        return {"ok": True, "rows": rows, "truncated": len(res) > limit}

    # ---------------------------------------------------------------- actions
    def _next_id(self) -> URIRef:
        n = len(set(self.actions.subjects(RDF.type, NW.ActionRequest))) + 1
        return REQ[f"{AS_OF:%Y%m%d}-{n:03d}"]

    def propose(self, principal: str, action_type: str, target: str, rationale: str,
                evidence: list[str], parameters: dict | None = None) -> dict:
        parameters = parameters or {}
        problems: list[str] = []
        at = expand(action_type)
        agent = expand(principal)
        if (at, RDF.type, NW.ActionType) not in self.base:
            return {"status": "rejected", "problems": [f"{action_type} is not an action type in the catalogue. "
                    "Call describe_action_types to see the allowed actions."]}
        may = self.base.value(at, NW.agentMayPerform)
        if may is not None and may.toPython() is False:
            return {"status": "rejected", "problems": [f"{action_type} is reserved for people; agents may not request it."]}
        if (agent, NW.mayRequest, at) not in self.base:
            return {"status": "rejected", "problems": [f"{principal} is not permitted to request {action_type}."]}
        t = expand(target)
        want = self.base.value(at, NW.appliesTo)
        if (t, RDF.type, want) not in self.base:
            problems.append(f"Target {target} is not a {short(want)}.")
        for e in evidence:
            if not any(self.base.triples((expand(e), None, None))):
                problems.append(f"Evidence {e} does not exist in the graph.")

        # Build the request and validate it with SHACL against the data it refers to
        req = self._next_id()
        r = Graph()
        r.add((req, RDF.type, NW.ActionRequest)); r.add((req, RDF.type, PROV.Activity))
        rc = self.base.value(at, NW.requestClass)
        if rc: r.add((req, RDF.type, rc))
        r.add((req, NW.actionType, at)); r.add((req, NW.target, t))
        r.add((req, NW.rationale, Literal(rationale)))
        r.add((req, NW.asOf, Literal(AS_OF, datatype=XSD.date)))
        for e in evidence: r.add((req, NW.evidence, expand(e)))
        for k, v in parameters.items():
            if k == "severity": r.add((req, NW.severity, Literal(v)))
            else: r.add((req, NW[k], expand(v)))
        data = Graph()
        for tr in self.base: data.add(tr)
        for tr in r: data.add(tr)
        conforms, rg, _ = validate(data, shacl_graph=self.shapes, advanced=True, allow_warnings=True)
        if not conforms:
            for res in rg.subjects(RDF.type, URIRef("http://www.w3.org/ns/shacl#ValidationResult")):
                if rg.value(res, URIRef("http://www.w3.org/ns/shacl#focusNode")) != req: continue
                msg = str(rg.value(res, URIRef("http://www.w3.org/ns/shacl#resultMessage")))
                for full in sorted({str(o) for o in data.all_nodes() if isinstance(o, URIRef)}, key=len, reverse=True):
                    if full in msg: msg = msg.replace(full, short(full))
                problems.append(msg)
        warnings = self._warnings(at, parameters)

        approver = self.base.value(at, NW.requiresApprovalBy)
        status = "rejected" if problems else ("pending_approval" if approver else "executed")
        now = datetime(AS_OF.year, AS_OF.month, AS_OF.day, 9, 0, tzinfo=timezone.utc)
        for tr in r: self.actions.add(tr)
        self.actions.add((req, NW.status, Literal(status)))
        self.actions.add((req, PROV.wasAssociatedWith, agent))
        self.actions.add((req, PROV.startedAtTime, Literal(now)))
        if approver: self.actions.add((req, NW.requiresApprovalBy, approver))
        for p in problems: self.actions.add((req, NW.validationMessage, Literal(p)))
        for w in warnings: self.actions.add((req, NW.warning, Literal(w)))
        if status == "executed": self._apply(req, at, t, parameters)
        self.save()
        return {"request": short(req), "status": status, "problems": problems, "warnings": warnings,
                "approver": str(approver) if approver else None}

    def _warnings(self, at, parameters) -> list[str]:
        out = []
        if at == ACT["switch-supplier"] and "alternativeAgreement" in parameters:
            a = expand(parameters["alternativeAgreement"])
            to = self.base.value(a, NW.validTo)
            if to is not None and 0 <= (to.toPython() - AS_OF).days <= 30:
                out.append(f"{short(a)} ends on {to} ({(to.toPython() - AS_OF).days} days).")
            s = expand(parameters.get("affectedSupplier", ""))
            alt = self.base.value(a, NW.withSupplier)
            pa, pb = (self.base.value(self.base.value(x, NW.playedBy), NW.subsidiaryOf) for x in (s, alt))
            if pa is not None and pa == pb:
                out.append(f"Alternative supplier shares a parent company ({self.label(pa)}) with the affected supplier.")
        return out

    def _apply(self, req, at, target, parameters):
        if at == ACT["record-supplier-risk"]:
            risk = RISK[f"{AS_OF:%Y%m%d}-{short(target).split(':')[1]}"]
            self.actions.add((risk, RDF.type, NW.SupplierRisk))
            self.actions.add((risk, NW.concernsSupplier, target))
            self.actions.add((risk, NW.riskCategory, expand(parameters["riskCategory"])))
            self.actions.add((risk, NW.severity, Literal(parameters["severity"])))
            self.actions.add((risk, PROV.wasGeneratedBy, req))
        # Other action types change records owned by ERP or CRM: the graph records the approved
        # request, and the owning system makes the change (its CDC feed brings it back, Chapter 10).
        self.actions.set((req, NW.status, Literal("executed")))
        self.actions.add((req, PROV.endedAtTime, Literal(datetime(AS_OF.year, AS_OF.month, AS_OF.day, 9, 5, tzinfo=timezone.utc))))

    def decide(self, request: str, approver_name: str, approver_role: str, decision: str, note: str) -> dict:
        req = expand(request)
        status = self.actions.value(req, NW.status)
        if status is None:
            return {"ok": False, "error": f"{request} not found."}
        if str(status) != "pending_approval":
            return {"ok": False, "error": f"{request} is {status}, not pending approval."}
        needed = str(self.actions.value(req, NW.requiresApprovalBy))
        if approver_role != needed:
            return {"ok": False, "error": f"{request} needs approval by {needed}, not {approver_role}."}
        person = URIRef(f"https://data.northwind.example/id/person/{approver_name.lower().replace(' ', '-')}")
        self.actions.add((person, RDF.type, PROV.Person)); self.actions.add((person, RDFS.label, Literal(approver_name)))
        self.actions.add((req, NW.decidedBy, person)); self.actions.add((req, NW.decisionNote, Literal(note)))
        if decision == "approve":
            self.actions.add((req, NW.approvedBy, person))
            self._apply(req, self.actions.value(req, NW.actionType), self.actions.value(req, NW.target), {})
        else:
            self.actions.set((req, NW.status, Literal("declined")))
        self.save()
        return {"ok": True, "request": request, "status": str(self.actions.value(req, NW.status))}
