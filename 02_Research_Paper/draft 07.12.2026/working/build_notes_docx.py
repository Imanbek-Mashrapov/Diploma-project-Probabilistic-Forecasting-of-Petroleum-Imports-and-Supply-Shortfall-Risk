"""Render revision_report.md and unresolved_issues.md as simple Word documents in the draft folder."""
import importlib.util
from pathlib import Path

from docx import Document
from docx.shared import Cm, Pt

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("b", HERE / "build_docx_v2.py")
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)

import sys
JOBS = {"revision": ("revision_report.md", "Revision_Report_07.12.2026.docx"), "issues": ("unresolved_issues.md", "Unresolved_Issues_07.12.2026.docx"),
        "final": ("final_qa_report.md", "Final/Final_QA_Report.docx")}
for src, out in [JOBS[k] for k in (sys.argv[1:] or ["revision", "issues"])]:
    raw = (HERE / src).read_text(encoding="utf-8").split("\n")
    lines = []
    for l in raw:   # join hard-wrapped continuation lines of list items
        if l.startswith("  ") and l.strip() and lines and lines[-1].strip() and not l.lstrip().startswith(("- ", "|")):
            lines[-1] = lines[-1].rstrip() + " " + l.strip()
        else:
            lines.append(l)
    doc = Document(); b.styles(doc)
    s = doc.sections[0]
    s.page_height, s.page_width = Cm(29.7), Cm(21.0)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2.2)
    doc.styles["Normal"].font.size = Pt(11)
    title = lines[0].lstrip("# ").strip()
    h = doc.add_heading(level=1); b.runs(h, title, bold=True)
    rest = []
    for l in lines[1:]:
        if l.startswith("## "):
            rest.append("### " + l[3:])           # level-2 section style
        elif l.startswith("# "):
            rest.append("## " + l[2:])
        else:
            rest.append(l)
    # plain body: reuse the paper's block renderer in "appendix" mode (single spacing, compact tables)
    b.body(doc, ["## " + x[4:] if x.startswith("### ") else x for x in rest], appendix=True)
    for p in doc.paragraphs:
        if p.style.name in ("List Bullet", "List Number"):
            p.paragraph_format.line_spacing = 1.1
    doc.save(HERE.parent / out)
    print("saved", HERE.parent / out)
