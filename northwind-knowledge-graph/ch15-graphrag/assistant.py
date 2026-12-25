"""Northwind Q&A assistant: compare vector-only retrieval with graph retrieval on the evaluation set."""
import json, re
import vector_rag as V
import graph_tools as G
evalset = json.load(open("eval-set.json")); plans = json.load(open("llm-plans.json"))

def graph_context(qid):
    plan = plans[qid]; log = []
    iri, label = G.link(plan["mention"]); log.append(f"linked '{plan['mention']}' -> {label}")
    if "tool" in plan:
        rows, cols = G.run_tool(plan["tool"], iri)
        facts = G.verbalise(rows, [str(c) for c in cols], plan["tool"]) + [f"[{plan['tool']}] rows={len(rows)}"]
        log.append(f"tool {plan['tool']} -> {len(rows)} rows")
        return facts, log
    for n, q in enumerate(plan["sparql"], 1):
        q = G.PFX + q
        errs = G.obqc(q)
        if errs:
            log.append(f"generated query {n} rejected by ontology check: {errs[0]}"); continue
        rows, cols = G.run_sparql(q)
        log.append(f"generated query {n} passed the ontology check -> {len(rows)} rows")
        return G.verbalise(rows, cols, "text-to-SPARQL"), log
    return ["no valid query"], log

def recall(context, required):
    text = " ".join(context).lower()
    hits = [any(alt.lower() in text for alt in r.split("|")) for r in required]
    return sum(hits) / len(hits), hits

results = []
for q in evalset:
    vctx = [t for _, _, t in V.retrieve(q["question"])]
    gctx, log = graph_context(q["id"])
    vr, vh = recall(vctx, q["required"]); gr, gh = recall(gctx, q["required"])
    results.append(dict(id=q["id"], type=q["type"], question=q["question"], vector_recall=vr, graph_recall=gr,
                        vector_words=sum(len(t.split()) for t in vctx), graph_words=sum(len(t.split()) for t in gctx),
                        vector_docs=[n for n, _, _ in V.retrieve(q["question"])], graph_context=gctx, graph_log=log))
    print(f"{q['id']} {q['type']:12s} vector {vr:.2f} ({results[-1]['vector_words']:3d} words)   graph {gr:.2f} ({results[-1]['graph_words']:3d} words)")
    for l in log: print("      ", l)
    for f in gctx: print("      ", f)
mv = sum(r["vector_recall"] for r in results) / len(results); mg = sum(r["graph_recall"] for r in results) / len(results)
print(f"\nMean context recall: vector {mv:.2f}   graph {mg:.2f}")
print(f"Mean context size: vector {sum(r['vector_words'] for r in results)/len(results):.0f} words   graph {sum(r['graph_words'] for r in results)/len(results):.0f} words")
json.dump(results, open("results.json", "w"), indent=1, ensure_ascii=False)
