import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment
d = json.load(open("scorecard.json"))
C, O, S, Wt = d["criteria"], d["options"], d["scores"], d["weights"]
F = lambda **k: Font(name="Arial", **k)
BLUE, YELLOW = "0000FF", PatternFill("solid", fgColor="FFFF00")
HEAD = PatternFill("solid", fgColor="E6E9FA")
thin = Border(bottom=Side(style="thin", color="8A90A2"))
wb = Workbook()

# ---- How to use
h = wb.active; h.title = "How to use"
lines = ["Graph platform selection scorecard",
 "From 'Mastering Enterprise Ontology and Knowledge Graphs', Chapter 13.",
 "",
 "1. On the Gates sheet, list your must-haves for each workload and enter 1 (meets) or 0 (does not) per option.",
 "2. On the Scorecard sheet, set the weights for each workload. Each weight column must total 100.",
 "3. Score each option 1 to 5 per criterion for YOUR requirements (5 = fully meets).",
 "4. Read the results rows: an option that fails any gate shows 'Fails gate' instead of a score.",
 "",
 "Legend: blue text = inputs; yellow fill = cells you are expected to change.",
 "The values supplied are Northwind's worked example, not vendor ratings. Replace them with your own.",
 "Options are platform archetypes. Score named products only after proof-of-concept testing."]
for i, t in enumerate(lines, 1):
    h.cell(i, 1, t).font = F(bold=(i == 1), size=14 if i == 1 else 11)
h.column_dimensions["A"].width = 110

# ---- Gates
g = wb.create_sheet("Gates")
g["A1"] = "Must-have gates (1 = meets, 0 = does not)"; g["A1"].font = F(bold=True, size=13)
hdr = ["Workload", "Gate"] + O
for j, t in enumerate(hdr, 1):
    c = g.cell(3, j, t); c.font = F(bold=True); c.fill = HEAD; c.alignment = Alignment(wrap_text=True, vertical="top")
gates = [("Semantic core", "SPARQL 1.1 and native SHACL validation", [1, 0, 0, 0]),
         ("Semantic core", "Named-graph or equivalent provenance", [1, 1, 0, 0]),
         ("Semantic core", "Enterprise SSO and role-based access", [1, 1, 1, 1]),
         ("Traversal serving", "Millisecond multi-hop traversal at Northwind scale", [1, 1, 1, 1]),
         ("Traversal serving", "Enterprise SSO and role-based access", [1, 1, 1, 1])]
for i, (wl, gate, vals) in enumerate(gates, 4):
    g.cell(i, 1, wl).font = F(); g.cell(i, 2, gate).font = F()
    for j, v in enumerate(vals, 3):
        c = g.cell(i, j, v); c.font = F(color=BLUE); c.fill = YELLOW; c.alignment = Alignment(horizontal="center")
g["A10"] = "All gates passed: Semantic core"; g["A11"] = "All gates passed: Traversal serving"
for r, rng in ((10, (4, 6)), (11, (7, 8))):
    g.cell(r, 1).font = F(bold=True)
    for j in range(3, 7):
        col = g.cell(3, j).column_letter
        c = g.cell(r, j, f"=MIN({col}{rng[0]}:{col}{rng[1]})"); c.font = F(bold=True); c.alignment = Alignment(horizontal="center")
g.column_dimensions["A"].width = 30; g.column_dimensions["B"].width = 52
for col in "CDEF": g.column_dimensions[col].width = 22
g.row_dimensions[3].height = 45

# ---- Scorecard
s = wb.create_sheet("Scorecard")
s["A1"] = "Weighted scorecard (scores 1-5, weights total 100 per workload)"; s["A1"].font = F(bold=True, size=13)
hdr = ["Criterion", "Weight: Semantic core", "Weight: Traversal serving"] + O
for j, t in enumerate(hdr, 1):
    c = s.cell(3, j, t); c.font = F(bold=True); c.fill = HEAD; c.alignment = Alignment(wrap_text=True, vertical="top")
for i, crit in enumerate(C, 4):
    s.cell(i, 1, crit).font = F()
    for j, wl in ((2, "Semantic core"), (3, "Traversal serving")):
        c = s.cell(i, j, Wt[wl][i - 4]); c.font = F(color=BLUE); c.fill = YELLOW; c.alignment = Alignment(horizontal="center")
    for j, opt in enumerate(O, 4):
        c = s.cell(i, j, S[opt][i - 4]); c.font = F(color=BLUE); c.fill = YELLOW; c.alignment = Alignment(horizontal="center")
s["A12"] = "Weights total (must be 100)"; s["A12"].font = F(bold=True)
for col in "BC":
    c = s[f"{col}12"]; c.value = f"=SUM({col}4:{col}11)"; c.font = F(bold=True); c.alignment = Alignment(horizontal="center")
rows = [(14, "Weighted score: Semantic core", "B", 10), (15, "Weighted score: Traversal serving", "C", 11)]
for r, label, wcol, grow in rows:
    s.cell(r, 1, label).font = F(bold=True)
    s.cell(r + 3, 1, label.replace("Weighted score", "Result after gates")).font = F(bold=True)
    for j in range(4, 8):
        col = s.cell(3, j).column_letter
        gcol = chr(ord("C") + j - 4)
        c = s.cell(r, j, f"=SUMPRODUCT(${wcol}$4:${wcol}$11,{col}4:{col}11)/100")
        c.font = F(); c.number_format = "0.00"; c.alignment = Alignment(horizontal="center")
        c2 = s.cell(r + 3, j, f'=IF(Gates!{gcol}{grow}=1,{col}{r},"Fails gate")')
        c2.font = F(bold=True); c2.number_format = "0.00"; c2.alignment = Alignment(horizontal="center")
s["A20"] = "Example values are Northwind's judgements for its own requirements (Chapter 13 worked example), not vendor ratings."
s["A20"].font = F(italic=True, color="5B6275")
s["B3"].comment = Comment("Weights for the semantic-core workload. Enter whole numbers totalling 100.", "Scorecard")
s.column_dimensions["A"].width = 36
for col in "BC": s.column_dimensions[col].width = 16
for col in "DEFG": s.column_dimensions[col].width = 22
s.row_dimensions[3].height = 48
s.freeze_panes = "B4"
wb.save("Graph platform scorecard.xlsx")
