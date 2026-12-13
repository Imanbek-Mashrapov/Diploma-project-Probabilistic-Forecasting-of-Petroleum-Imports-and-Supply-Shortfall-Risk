"""Build the research paper (Word) from working/paper.md in the Ala-Too thesis-template style.

usage: python build_docx.py            (run from any folder; paths are resolved from this file)
Output: ../Research_Paper_Draft_07.12.2026.docx
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SRC = HERE / "paper.md"
OUT = HERE.parent / "Research_Paper_Draft_07.12.2026.docx"

FONT = "Book Antiqua"
RED = RGBColor(0x8B, 0x10, 0x10)
INK = RGBColor(0x1A, 0x1A, 0x1A)
DATE = "December 7, 2026"


# ------------------------------------------------------------------ helpers
def set_cell_shading(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def rule(doc, before=0, after=0):
    p = doc.add_paragraph()
    p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(before), Pt(after)
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr"); bottom = OxmlElement("w:bottom")
    for k, v in (("w:val", "single"), ("w:sz", "6"), ("w:space", "1"), ("w:color", "333333")):
        bottom.set(qn(k), v)
    bdr.append(bottom); pPr.append(bdr)
    return p


def add_runs(p, text, size=None, color=None, italic=False, bold=False):
    """Inline **bold** and *italic*."""
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not part:
            continue
        b, i = bold, italic
        if part.startswith("**") and part.endswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, i = part[1:-1], True
        r = p.add_run(part)
        r.bold, r.italic = b, i
        if size:
            r.font.size = Pt(size)
        if color is not None:
            r.font.color.rgb = color
    return p


def para(doc, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=None, first_indent=True, after=6, **kw):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_after, pf.line_spacing = Pt(after), 1.15
    if first_indent:
        pf.first_line_indent = Cm(0.6)
    return add_runs(p, text, size=size, **kw)


def page_break(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def field(paragraph, instr):
    r = paragraph.add_run()
    for tag, attr in (("w:fldChar", {"w:fldCharType": "begin"}), ("w:instrText", None), ("w:fldChar", {"w:fldCharType": "separate"})):
        el = OxmlElement(tag)
        if attr:
            for k, v in attr.items():
                el.set(qn(k), v)
        else:
            el.set(qn("xml:space"), "preserve"); el.text = instr
        r._r.append(el)
    t = paragraph.add_run("Right-click and choose Update Field to build the table of contents." if "TOC" in instr else "")
    t.italic = True
    end = OxmlElement("w:fldChar"); end.set(qn("w:fldCharType"), "end")
    paragraph.add_run()._r.append(end)


def page_numbers(section, fmt="decimal", start=None):
    sectPr = section._sectPr
    pg = sectPr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType"); sectPr.append(pg)
    pg.set(qn("w:fmt"), fmt)
    if start is not None:
        pg.set(qn("w:start"), str(start))
    fp = section.footer.paragraphs[0] if section.footer.paragraphs else section.footer.add_paragraph()
    section.footer.is_linked_to_previous = False
    fp.text = ""
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field(fp, "PAGE")


# ------------------------------------------------------------------ markdown parsing
def parse(md):
    """Split paper.md into front matter and body blocks."""
    lines = md.replace("\r\n", "\n").split("\n")
    title = next(l[2:].strip() for l in lines if l.startswith("# "))
    sections, cur = {}, None
    for l in lines:
        if l.startswith("## ") and l[3:].strip() in ("Authors and Affiliations", "Abstract", "Keywords", "List of Abbreviations"):
            cur = l[3:].strip(); sections[cur] = []; continue
        if l.startswith("# 1 "):
            break
        if cur:
            sections[cur].append(l)
    body_start = next(i for i, l in enumerate(lines) if l.startswith("# 1 "))
    return title, {k: "\n".join(v).strip() for k, v in sections.items()}, lines[body_start:]


def table_rows(block):
    return [[c.strip() for c in l.strip().strip("|").split("|")] for l in block]


def add_table(doc, rows, caption=None):
    if caption:
        p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        m = re.match(r"(Table \d+\.)(.*)", caption)
        r = p.add_run(m.group(1) if m else caption); r.bold = True; r.font.size = Pt(9.5)
        if m:
            add_runs(p, m.group(2), size=9.5)
    ncol = max(len(r) for r in rows)
    t = doc.add_table(rows=len(rows), cols=ncol)
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, r in enumerate(rows):
        for j in range(ncol):
            cell = t.cell(i, j)
            cell.text = ""
            p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            add_runs(p, r[j] if j < len(r) else "", size=8.5, bold=(i == 0))
            if i == 0:
                set_cell_shading(cell, "EDEDED")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_figure(doc, caption, path):
    f = (REPO / path).resolve()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    if f.exists():
        p.add_run().add_picture(str(f), width=Cm(14.5))
    else:
        add_runs(p, f"[MISSING FIGURE: {path}]", color=RED)
    c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER; c.paragraph_format.space_after = Pt(10)
    m = re.match(r"(Figure \d+\.)(.*)", caption)
    if m:
        r = c.add_run(m.group(1)); r.bold = True; r.font.size = Pt(9.5)
        add_runs(c, m.group(2), size=9.5)
    else:
        add_runs(c, caption, size=9.5)


def body(doc, lines):
    i, n = 0, len(lines)
    pending_caption = None
    in_refs = False
    eqn = [0]
    while i < n:
        l = lines[i].rstrip()
        if not l.strip():
            i += 1; continue
        if l.startswith("# "):
            text = l[2:].strip()
            in_refs = text.lower() == "references"
            h = doc.add_heading(level=1); h.paragraph_format.page_break_before = bool(re.match(r"\d+ ", text)) or in_refs
            add_runs(h, text, bold=True)
            i += 1; continue
        if l.startswith("## ") or l.startswith("### "):
            lvl = 2 if l.startswith("## ") else 3
            h = doc.add_heading(level=lvl); add_runs(h, l.lstrip("#").strip(), bold=True)
            i += 1; continue
        m = re.match(r"^!\[(.*)\]\((.*)\)\s*$", l)
        if m:
            add_figure(doc, m.group(1), m.group(2)); i += 1; continue
        if re.match(r"^Table \d+\.", l) and i + 1 < n and lines[i + 1].lstrip().startswith("|"):
            pending_caption = l; i += 1; continue
        if l.lstrip().startswith("|"):
            block = []
            while i < n and lines[i].lstrip().startswith("|"):
                block.append(lines[i]); i += 1
            rows = [r for r in table_rows(block) if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
            add_table(doc, rows, pending_caption); pending_caption = None
            continue
        if l.startswith("$$"):
            eq = l.strip("$ ").strip()
            eqn[0] += 1
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(eq); r.italic = True; r.font.name = "Cambria Math"
            p.add_run(f"  ({eqn[0]})")
            i += 1; continue
        if re.match(r"^\s*([-*]|\d+\.)\s+", l):
            while i < n and re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]):
                item = re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[i])
                style = "List Number" if re.match(r"^\s*\d+\.", lines[i]) else "List Bullet"
                p = doc.add_paragraph(style=style); p.paragraph_format.space_after = Pt(2)
                add_runs(p, item)
                i += 1
            continue
        # paragraph: join wrapped lines
        buf = [l.strip()]
        i += 1
        while i < n and lines[i].strip() and not re.match(r"^(#|\||!\[|\$\$|\s*([-*]|\d+\.)\s|Table \d+\.)", lines[i]):
            buf.append(lines[i].strip()); i += 1
        text = " ".join(buf)
        if in_refs:
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf = p.paragraph_format; pf.left_indent = Cm(0.8); pf.first_line_indent = Cm(-0.8); pf.space_after = Pt(4)
            add_runs(p, text, size=10)
        else:
            para(doc, text)


# ------------------------------------------------------------------ document
def styles(doc):
    st = doc.styles
    normal = st["Normal"]; normal.font.name = FONT; normal.font.size = Pt(11); normal.font.color.rgb = INK
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    for name, size, before, after in (("Heading 1", 18, 12, 10), ("Heading 2", 13.5, 12, 4), ("Heading 3", 11.5, 8, 3)):
        s = st[name]; s.font.name = FONT; s.font.size = Pt(size); s.font.bold = True; s.font.color.rgb = INK
        s.element.rPr.rFonts.set(qn("w:asciiTheme"), FONT) if False else None
        rpr = s.element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts"); rpr.append(rf)
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rf.set(qn(a), FONT)
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if rf.get(qn(a)) is not None:
                del rf.attrib[qn(a)]
        s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(before), Pt(after)
        s.paragraph_format.keep_with_next = True


def centered(doc, text, size=11, color=None, bold=False, italic=False, before=0, after=4, caps=False):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(before), Pt(after)
    r = p.add_run(text); r.font.size = Pt(size); r.bold = bold; r.italic = italic; r.font.small_caps = caps
    if color is not None:
        r.font.color.rgb = color
    return p


def build():
    title, front, lines = parse(SRC.read_text(encoding="utf-8"))
    authors = [l.strip() for l in front.get("Authors and Affiliations", "").split("\n") if l.strip()]
    doc = Document()
    styles(doc)
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
    sec.left_margin = sec.right_margin = Cm(2.5); sec.top_margin = Cm(2.5); sec.bottom_margin = Cm(2.3)

    # title page (template layout)
    centered(doc, "Ala-Too International University", 17, RED, before=90, after=40, caps=True)
    rule(doc)
    centered(doc, title, 18, bold=True, before=10, after=10)
    rule(doc, after=30)
    t = doc.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    left, right = t.cell(0, 0), t.cell(0, 1)
    lp = left.paragraphs[0]; r = lp.add_run("Author:"); r.italic = True
    lp2 = left.add_paragraph(); r = lp2.add_run("Iman Mashrapov"); r.font.color.rgb = RED
    rp = right.paragraphs[0]; rp.alignment = WD_ALIGN_PARAGRAPH.RIGHT; r = rp.add_run("Supervisor:"); r.italic = True
    rp2 = right.add_paragraph(); rp2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = rp2.add_run("[Supervisor name, title]"); r.font.color.rgb = RED
    centered(doc, "A research paper submitted for the diploma project", 11, italic=True, before=90, after=6)
    centered(doc, "in the", 11, italic=True, after=6)
    centered(doc, "Applied Mathematics and Informatics Department", 11, RED, after=70)
    centered(doc, DATE, 11)
    page_break(doc)

    # declaration of authorship (template page)
    h = doc.add_heading("Declaration of Authorship", level=1)
    para(doc, f"I, Iman Mashrapov, declare that this paper titled “{title}” and the work presented in it are my own. I confirm that:",
         first_indent=False)
    for b in ("This work was done wholly or mainly while in candidature for a degree at this University.",
              "Where any part of this paper has previously been submitted for a degree or any other qualification at this University or any other institution, this has been clearly stated.",
              "Where I have consulted the published work of others, this is always clearly attributed.",
              "Where I have quoted from the work of others, the source is always given. With the exception of such quotations, this paper is entirely my own work.",
              "I have acknowledged all main sources of help.",
              "Where the paper is based on work done by myself jointly with others, I have made clear exactly what was done by others and what I have contributed myself."):
        p = doc.add_paragraph(style="List Bullet"); add_runs(p, b)
    for lab in ("Signed:", "Date:"):
        p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(18); p.add_run(lab + " " + "_" * 45)
    page_break(doc)

    # abstract page
    centered(doc, "ALA-TOO INTERNATIONAL UNIVERSITY", 11, RED, before=20, after=6)
    centered(doc, "Abstract", 20, italic=True, after=6)
    centered(doc, "Faculty of Engineering and Informatics", 11, RED, after=0)
    centered(doc, "Applied Mathematics and Informatics Department", 11, RED, after=8)
    centered(doc, "BSc", 10, after=8)
    centered(doc, title, 11.5, bold=True, after=2)
    centered(doc, "by Iman Mashrapov", 11, after=14)
    para(doc, front.get("Abstract", ""), first_indent=False)
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(8)
    r = p.add_run("Keywords: "); r.bold = True
    add_runs(p, front.get("Keywords", ""))
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(14)
    r = p.add_run("Authors and affiliations"); r.bold = True; r.font.size = Pt(10)
    for a in authors:
        add_runs(doc.add_paragraph(), a, size=10).paragraph_format.space_after = Pt(0)
    page_break(doc)

    # contents
    doc.add_heading("Contents", level=1)
    field(doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u')
    page_break(doc)

    # abbreviations
    abbr = [l for l in front.get("List of Abbreviations", "").split("\n") if l.strip().startswith("|")]
    if abbr:
        doc.add_heading("List of Abbreviations", level=1)
        rows = [r for r in table_rows(abbr) if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)][1:]
        t = doc.add_table(rows=len(rows), cols=2)
        for i, (a, m) in enumerate(rows):
            t.cell(i, 0).text = ""; add_runs(t.cell(i, 0).paragraphs[0], a, bold=True, size=10)
            t.cell(i, 1).text = ""; add_runs(t.cell(i, 1).paragraphs[0], m, size=10)
            t.cell(i, 0).width = Cm(3); t.cell(i, 1).width = Cm(11)

    # main matter in a new section with arabic page numbers
    page_numbers(doc.sections[0], "lowerRoman", 1)
    new = doc.add_section(WD_SECTION.NEW_PAGE)
    page_numbers(new, "decimal", 1)
    body(doc, lines)
    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    build()
