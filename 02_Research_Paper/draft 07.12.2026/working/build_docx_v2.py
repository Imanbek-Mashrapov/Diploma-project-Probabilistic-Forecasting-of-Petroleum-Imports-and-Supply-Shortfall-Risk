"""Build the revised research paper (AIU thesis-template layout) from working/paper_v2.md + working/appendix.md.

usage: python build_docx_v2.py
Output: ../Research_Paper_Revised_07.12.2026.docx
Layout: A4, 2.5 cm margins; Book Antiqua 12 pt, 1.5 line spacing, justified, 1.25 cm first-line indent;
chapters open on a new page with a centred "Chapter N" line and title; sections 14 pt bold, subsections 12 pt bold;
roman page numbers for front matter, arabic from Chapter 1; Appendix after Chapter 6, References last.
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SRC, APX = HERE / "paper_v2.md", HERE / "appendix.md"
OUT = HERE.parent / "Research_Paper_Revised_07.12.2026.docx"

FONT = "Book Antiqua"
RED = RGBColor(0x8B, 0x10, 0x10)
INK = RGBColor(0x1A, 0x1A, 0x1A)
DATE = "December 7, 2026"
BODY_PT, TABLE_PT, APX_TABLE_PT, CAPTION_PT, REF_PT = 12, 9, 8, 10, 10


# ------------------------------------------------------------------ low-level helpers
def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    for k, v in (("w:val", "clear"), ("w:color", "auto"), ("w:fill", fill)):
        shd.set(qn(k), v)
    tcPr.append(shd)


def no_split_rows(table, header_repeat=True):
    for i, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit"); trPr.append(cs)
        if i == 0 and header_repeat:
            th = OxmlElement("w:tblHeader"); trPr.append(th)


def rule(doc, before=0, after=0):
    p = doc.add_paragraph()
    p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(before), Pt(after)
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr"); bottom = OxmlElement("w:bottom")
    for k, v in (("w:val", "single"), ("w:sz", "6"), ("w:space", "1"), ("w:color", "333333")):
        bottom.set(qn(k), v)
    bdr.append(bottom); pPr.append(bdr)


def runs(p, text, size=None, color=None, italic=False, bold=False):
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*)", text):
        if not part:
            continue
        b, i = bold, italic
        if part.startswith("**") and part.endswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, i = part[1:-1], True
        r = p.add_run(part); r.bold, r.italic = b, i
        if size:
            r.font.size = Pt(size)
        if color is not None:
            r.font.color.rgb = color
    return p


def fmt(p, size=None, spacing=1.5, before=0, after=3, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, keep_next=False):
    pf = p.paragraph_format
    p.alignment = align
    pf.space_before, pf.space_after = Pt(before), Pt(after)
    pf.line_spacing = spacing
    pf.first_line_indent = Cm(1.25) if indent else None
    pf.keep_with_next = keep_next
    return p


def body_para(doc, text):
    return runs(fmt(doc.add_paragraph()), text)


def page_break(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def field(paragraph, instr, placeholder=""):
    r = paragraph.add_run()
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin"); r._r.append(b)
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr; r._r.append(it)
    s = OxmlElement("w:fldChar"); s.set(qn("w:fldCharType"), "separate"); r._r.append(s)
    paragraph.add_run(placeholder)
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
    paragraph.add_run()._r.append(e)


def page_numbers(section, fmt_="decimal", start=None):
    sectPr = section._sectPr
    pg = sectPr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType"); sectPr.append(pg)
    pg.set(qn("w:fmt"), fmt_)
    if start is not None:
        pg.set(qn("w:start"), str(start))
    section.footer.is_linked_to_previous = False
    fp = section.footer.paragraphs[0]
    fp.text = ""; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field(fp, "PAGE")


def centered(doc, text, size=12, color=None, bold=False, italic=False, before=0, after=4, caps=False):
    p = fmt(doc.add_paragraph(), spacing=1.15, before=before, after=after, indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run(text); r.font.size = Pt(size); r.bold = bold; r.italic = italic; r.font.small_caps = caps
    if color is not None:
        r.font.color.rgb = color
    return p


def styles(doc):
    st = doc.styles
    n = st["Normal"]; n.font.name = FONT; n.font.size = Pt(BODY_PT); n.font.color.rgb = INK
    n.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    spec = {"Heading 1": (22, 0, 18), "Heading 2": (14, 14, 6), "Heading 3": (12, 10, 4)}
    for name, (size, before, after) in spec.items():
        s = st[name]; s.font.name = FONT; s.font.size = Pt(size); s.font.bold = True; s.font.color.rgb = INK; s.font.italic = False
        rpr = s.element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts"); rpr.append(rf)
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rf.set(qn(a), FONT)
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if rf.get(qn(a)) is not None:
                del rf.attrib[qn(a)]
        pf = s.paragraph_format
        pf.space_before, pf.space_after, pf.keep_with_next, pf.line_spacing = Pt(before), Pt(after), True, 1.15
    st["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    from docx.enum.style import WD_STYLE_TYPE
    for name, size, ind in (("TOC 1", 11, 0), ("TOC 2", 10.5, 0.6)):
        try:
            s = st[name]
        except KeyError:
            s = st.add_style(name, WD_STYLE_TYPE.PARAGRAPH); s.base_style = st["Normal"]
        s.font.size = Pt(size); s.font.name = FONT
        s.paragraph_format.space_after = Pt(1); s.paragraph_format.space_before = Pt(2 if name == "TOC 1" else 0)
        s.paragraph_format.line_spacing = 1.0; s.paragraph_format.left_indent = Cm(ind); s.paragraph_format.first_line_indent = Cm(0)
    for lst in ("List Bullet", "List Number"):
        st[lst].font.name = FONT; st[lst].font.size = Pt(BODY_PT)


# ------------------------------------------------------------------ blocks
def table_rows(block):
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in block]
    return [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]


def add_caption(doc, caption, kind):
    p = fmt(doc.add_paragraph(), spacing=1.0, before=6 if kind == "Table" else 2, after=4 if kind == "Table" else 10,
            indent=False, align=WD_ALIGN_PARAGRAPH.CENTER if kind == "Figure" else WD_ALIGN_PARAGRAPH.LEFT, keep_next=(kind == "Table"))
    m = re.match(rf"({kind} [A-F]?\d+\.)(.*)", caption)
    if m:
        r = p.add_run(m.group(1)); r.bold = True; r.font.size = Pt(CAPTION_PT)
        runs(p, m.group(2), size=CAPTION_PT)
    else:
        runs(p, caption, size=CAPTION_PT)


def add_table(doc, rows, caption, appendix):
    if caption:
        add_caption(doc, caption, "Table")
    size = APX_TABLE_PT if appendix else TABLE_PT
    ncol = max(len(r) for r in rows)
    t = doc.add_table(rows=len(rows), cols=ncol)
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, r in enumerate(rows):
        for j in range(ncol):
            cell = t.cell(i, j); cell.text = ""
            p = cell.paragraphs[0]
            fmt(p, spacing=1.0, after=0, indent=False, align=WD_ALIGN_PARAGRAPH.LEFT, keep_next=(i < len(rows) - 1))
            runs(p, r[j] if j < len(r) else "", size=size, bold=(i == 0))
            if i == 0:
                shade(cell, "E4E9F0")
    no_split_rows(t)
    sp = doc.add_paragraph(); fmt(sp, spacing=1.0, after=0, indent=False)
    sp.paragraph_format.line_spacing = Pt(6)


def add_figure(doc, caption, path):
    f = (REPO / path).resolve()
    p = fmt(doc.add_paragraph(), spacing=1.0, before=6, after=2, indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
    if f.exists():
        width = Cm(15.0) if "framework" in path else (Cm(15.0) if "workflow" in path else Cm(11.0))
        p.add_run().add_picture(str(f), width=width)
    else:
        runs(p, f"[MISSING FIGURE: {path}]", color=RED)
    add_caption(doc, caption, "Figure")


def chapter_heading(doc, number, title):
    h = doc.add_heading(level=1)
    h.paragraph_format.page_break_before = True; h.paragraph_format.space_after = Pt(18)
    r = h.add_run(f"Chapter {number}"); r.bold = True; r.font.size = Pt(16)
    r.add_break()
    r2 = h.add_run(title); r2.bold = True


def body(doc, lines, appendix=False):
    i, n = 0, len(lines)
    caption, mode, eqn = None, "body", [0]
    while i < n:
        l = lines[i].rstrip()
        if not l.strip():
            i += 1; continue
        if l.startswith("# "):
            text = l[2:].strip()
            m = re.match(r"^(\d+)\s+(.*)$", text)
            if m:
                mode = "body"; chapter_heading(doc, m.group(1), m.group(2))
            elif text.lower() in ("references", "appendix"):
                mode = "refs" if text.lower() == "references" else "appendix"
                h = doc.add_heading(level=1); runs(h, text, bold=True)
                h.paragraph_format.page_break_before = True; h.paragraph_format.space_after = Pt(14)
            else:  # unnumbered section such as Data and Code Availability
                mode = "body"
                h = doc.add_heading(level=2); runs(h, text, bold=True)
            i += 1; continue
        if l.startswith("## ") or l.startswith("### "):
            lvl = 2 if l.startswith("## ") else 3
            h = doc.add_heading(level=lvl); runs(h, l.lstrip("#").strip(), bold=True)
            i += 1; continue
        m = re.match(r"^!\[(.*)\]\((.*)\)\s*$", l)
        if m:
            add_figure(doc, m.group(1), m.group(2)); i += 1; continue
        if re.match(r"^Table [A-F]?\d+\.", l):
            caption = l; i += 1
            while i < n and not lines[i].strip():
                i += 1
            continue
        if l.lstrip().startswith("|"):
            block = []
            while i < n and lines[i].lstrip().startswith("|"):
                block.append(lines[i]); i += 1
            add_table(doc, table_rows(block), caption, mode == "appendix"); caption = None
            continue
        if l.startswith("$$"):
            eqn[0] += 1
            p = fmt(doc.add_paragraph(), spacing=1.2, before=2, after=6, indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
            r = p.add_run(l.strip("$ ").strip()); r.italic = True; r.font.name = "Cambria Math"
            p.add_run(f"  ({eqn[0]})")
            i += 1; continue
        if re.match(r"^\s*([-*]|\d+\.)\s+", l):
            while i < n and re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]):
                item = re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[i])
                style = "List Number" if re.match(r"^\s*\d+\.", lines[i]) else "List Bullet"
                p = doc.add_paragraph(style=style); fmt(p, after=2, indent=False)
                runs(p, item); i += 1
            continue
        buf = [l.strip()]; i += 1
        while i < n and lines[i].strip() and not re.match(r"^(#|\||!\[|\$\$|\s*([-*]|\d+\.)\s|Table [A-F]?\d+\.)", lines[i]):
            buf.append(lines[i].strip()); i += 1
        text = " ".join(buf)
        if mode == "refs":
            p = doc.add_paragraph(); fmt(p, spacing=1.0, after=5, indent=False, align=WD_ALIGN_PARAGRAPH.LEFT)
            p.paragraph_format.left_indent = Cm(1.0); p.paragraph_format.first_line_indent = Cm(-1.0)
            runs(p, text, size=REF_PT)
        elif mode == "appendix":
            runs(fmt(doc.add_paragraph(), spacing=1.0, after=4), text, size=10.5)
        else:
            body_para(doc, text)


def parse(md):
    lines = md.replace("\r\n", "\n").split("\n")
    title = next(l[2:].strip() for l in lines if l.startswith("# "))
    front, cur = {}, None
    start = next(i for i, l in enumerate(lines) if re.match(r"^# 1 ", l))
    for l in lines[:start]:
        if l.startswith("## "):
            cur = l[3:].strip(); front[cur] = []; continue
        if cur:
            front[cur].append(l)
    return title, {k: "\n".join(v).strip() for k, v in front.items()}, lines[start:]


def build():
    title, front, lines = parse(SRC.read_text(encoding="utf-8"))
    # Appendix goes after Chapter 6 (and Data and Code Availability), before References
    ref_i = next(i for i, l in enumerate(lines) if l.strip() == "# References")
    main_lines, ref_lines = lines[:ref_i], lines[ref_i:]
    apx_lines = APX.read_text(encoding="utf-8").split("\n") if APX.exists() else []

    doc = Document(); styles(doc)
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
    sec.left_margin = sec.right_margin = sec.top_margin = Cm(2.5); sec.bottom_margin = Cm(2.5)

    # Title page
    centered(doc, "Ala-Too International University", 18, RED, before=70, after=34, caps=True)
    rule(doc)
    centered(doc, title, 18, bold=True, before=10, after=10)
    rule(doc, after=34)
    t = doc.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    lc, rc = t.cell(0, 0), t.cell(0, 1)
    runs(fmt(lc.paragraphs[0], spacing=1.15, after=0, indent=False, align=WD_ALIGN_PARAGRAPH.LEFT), "*Author:*")
    runs(fmt(lc.add_paragraph(), spacing=1.15, after=0, indent=False, align=WD_ALIGN_PARAGRAPH.LEFT), "Iman Mashrapov", color=RED)
    runs(fmt(rc.paragraphs[0], spacing=1.15, after=0, indent=False, align=WD_ALIGN_PARAGRAPH.RIGHT), "*Supervisor:*")
    runs(fmt(rc.add_paragraph(), spacing=1.15, after=0, indent=False, align=WD_ALIGN_PARAGRAPH.RIGHT), "[Supervisor name, title]", color=RED)
    centered(doc, "A research paper submitted for the diploma project", 12, italic=True, before=80, after=6)
    centered(doc, "in the", 12, italic=True, after=6)
    centered(doc, "Applied Mathematics and Informatics Department", 12, RED, after=60)
    centered(doc, DATE, 12)
    page_break(doc)

    # Declaration of Authorship
    h = doc.add_heading(level=1); runs(h, "Declaration of Authorship", bold=True); h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    runs(fmt(doc.add_paragraph(), indent=False),
         f"I, Iman Mashrapov, declare that this paper titled “{title}” and the work presented in it are my own. I confirm that:")
    for b in ("This work was done wholly or mainly while in candidature for a degree at this University.",
              "Where any part of this paper has previously been submitted for a degree or any other qualification at this University or any other institution, this has been clearly stated.",
              "Where I have consulted the published work of others, this is always clearly attributed.",
              "Where I have quoted from the work of others, the source is always given. With the exception of such quotations, this paper is entirely my own work.",
              "I have acknowledged all main sources of help.",
              "Where the paper is based on work done by myself jointly with others, I have made clear exactly what was done by others and what I have contributed myself."):
        p = doc.add_paragraph(style="List Bullet"); fmt(p, spacing=1.3, after=3, indent=False); runs(p, b)
    for lab in ("Signed:", "Date:"):
        p = fmt(doc.add_paragraph(), before=20, indent=False); p.add_run(f"{lab} " + "_" * 44)
    page_break(doc)

    # Abstract page
    centered(doc, "ALA-TOO INTERNATIONAL UNIVERSITY", 12, RED, before=0, after=4)
    centered(doc, "Abstract", 22, italic=True, after=4)
    centered(doc, "Faculty of Engineering and Informatics", 12, RED, after=0)
    centered(doc, "Applied Mathematics and Informatics Department", 12, RED, after=6)
    centered(doc, "BSc", 11, after=6)
    centered(doc, title, 12, bold=True, after=2)
    centered(doc, "by Iman Mashrapov", 12, after=10)
    runs(fmt(doc.add_paragraph(), spacing=1.3, indent=False), front.get("Abstract", ""))
    p = fmt(doc.add_paragraph(), spacing=1.3, before=4, indent=False)
    r = p.add_run("Keywords: "); r.bold = True
    runs(p, front.get("Keywords", ""))
    aff = [l.strip() for l in front.get("Authors and Affiliations", "").split("\n") if l.strip()]
    if aff:
        p = fmt(doc.add_paragraph(), spacing=1.0, before=8, after=2, indent=False, align=WD_ALIGN_PARAGRAPH.LEFT)
        r = p.add_run("Authors and affiliations"); r.bold = True; r.font.size = Pt(10.5)
        for a in aff:
            runs(fmt(doc.add_paragraph(), spacing=1.0, after=0, indent=False, align=WD_ALIGN_PARAGRAPH.LEFT), a, size=10.5)
    page_break(doc)

    # Contents
    h = doc.add_heading(level=1); runs(h, "Contents", bold=True); h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    field(fmt(doc.add_paragraph(), spacing=1.0, indent=False), 'TOC \\o "1-2" \\h \\z \\u', "Right-click and choose Update Field.")

    # List of Abbreviations (compact, two pairs per row)
    abbr = [l for l in front.get("List of Abbreviations", "").split("\n") if l.strip().startswith("|")]
    if abbr:
        h = doc.add_heading(level=1); runs(h, "List of Abbreviations", bold=True); h.alignment = WD_ALIGN_PARAGRAPH.LEFT
        h.paragraph_format.space_before = Pt(18)
        pairs = table_rows(abbr)[1:]
        half = (len(pairs) + 1) // 2
        t = doc.add_table(rows=half, cols=4)
        for k, (a, m) in enumerate(pairs):
            row, col = k % half, (k // half) * 2
            for j, (txt, b) in enumerate(((a, True), (m, False))):
                c = t.cell(row, col + j); c.text = ""
                runs(fmt(c.paragraphs[0], spacing=1.0, after=1, indent=False, align=WD_ALIGN_PARAGRAPH.LEFT), txt, size=10, bold=b)
        for row in t.rows:
            for j, w in enumerate((Cm(1.8), Cm(6.2), Cm(1.8), Cm(6.2))):
                row.cells[j].width = w

    page_numbers(doc.sections[0], "lowerRoman", 1)
    new = doc.add_section(WD_SECTION.NEW_PAGE); page_numbers(new, "decimal", 1)
    body(doc, main_lines)
    if apx_lines:
        body(doc, apx_lines, appendix=True)
    body(doc, ref_lines)
    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    build()
