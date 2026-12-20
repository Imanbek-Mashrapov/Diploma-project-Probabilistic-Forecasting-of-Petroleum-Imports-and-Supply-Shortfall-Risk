"""Build the paper and the supplementary material as DOCX, then export both to PDF with MS Word.

usage: "C:/Program Files/Python311/python.exe" build.py     (needs python-docx, lxml, pywin32, PyMuPDF, pandas, pyarrow and MS Word)
Inputs: content_main.py, content_supp.py (table cells are read from 04_Experiments_and_Data by results.py), refs.bib, figures/*.png
Outputs, one folder up: revised_manuscript.{docx,pdf}, revised_supplementary_material.{docx,pdf}
"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT  # noqa: F401
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from lxml import etree

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
sys.path.insert(0, str(HERE))
import content_main as CM  # noqa: E402
import content_supp as CS  # noqa: E402

FONT = "Times New Roman"
BODY, SMALL, TABLE, CAPTION, REF = 10.5, 10, 9, 9, 9
TEXT_W = 17.0  # cm, A4 with 2 cm margins
XSL = etree.XSLT(etree.parse(r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL"))
RED = RGBColor(0xC0, 0x00, 0x00)


# ------------------------------------------------------------------ bibliography
def parse_bib(path):
    text = Path(path).read_text(encoding="utf-8")
    entries = {}
    for m in re.finditer(r"@(\w+)\{([^,]+),(.*?)\n\}", text, re.S):
        kind, key, body = m.group(1).lower(), m.group(2).strip(), m.group(3)
        fields = {}
        for f in re.finditer(r"(\w+)\s*=\s*\{(.*?)\},?\s*$", body, re.M):
            fields[f.group(1).lower()] = f.group(2)
        entries[key] = (kind, fields)
    return entries


def detex(s):
    for a, b in [(r'{\"e}', "ë"), (r"{\`e}", "è"), (r"{\'e}", "é"), (r"{\'c}", "ć"), (r"\&", "&"), ("--", "–"), ("`", "‘")]:
        s = s.replace(a, b)
    return s.replace("{", "").replace("}", "")


def authors(s):
    if s.startswith("{{"):
        return detex(s)
    names = [detex(a.strip()) for a in s.split(" and ")]
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return ", ".join(names[:-1]) + ", and " + names[-1]


ARTNO = {"hewamalage2022", "li2022", "saito2015", "kwon2026", "wang2018", "yolusever2026", "zhu2023"}


def ieee(key, kind, f):
    """IEEE reference string with *italic* markup."""
    a = authors(f.get("author", ""))
    t = detex(f.get("title", ""))
    url = f.get("url", "")
    link = f"doi: {url.replace('https://doi.org/', '')}" if url.startswith("https://doi.org/") else (
        f"[Online]. Available: {url}" if url else "")
    year = f.get("year", "")
    pages = detex(f.get("pages", ""))
    if kind == "article":
        parts = [f"{a}, \u201c{t},\u201d *{detex(f['journal'])}*"]
        if "volume" in f:
            parts.append(f"vol. {f['volume']}")
        if "number" in f:
            parts.append(f"no. {f['number']}")
        if pages:
            parts.append(("Art. no. " if key in ARTNO else ("pp. " if "–" in pages else "p. ")) + pages)
        parts.append(year)
        s = ", ".join(parts)
    elif kind in ("inproceedings", "incollection"):
        s = f"{a}, \u201c{t},\u201d in *{detex(f['booktitle'])}*, {year}" + (f", pp. {pages}" if pages else "")
    else:
        hp = detex(f.get("howpublished", ""))
        s = f"{a}, \u201c{t},\u201d" + (f" {hp}," if hp and hp != "n.d." else "") + ("" if year and year in hp else (f" {year}" if year else " n.d."))
    s = s.rstrip(",")
    if link.startswith("doi"):
        return s + ", " + link + "."
    return s + ("" if s.endswith(".") else ".") + (f" {link}" if link else "")


# ------------------------------------------------------------------ numbering
def roman(n):
    vals = [(10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out = ""
    for v, r in vals:
        while n >= v:
            out, n = out + r, n - v
    return out


def all_text(blocks):
    for b in blocks:
        if b[0] in ("p",):
            yield b[1]
        elif b[0] == "list":
            yield from b[1]
        elif b[0] == "fig":
            yield b[3]
        elif b[0] == "table":
            t = b[1]
            for panel in t.get("panels", [t]):
                yield from panel["header"]
                for r in panel["rows"]:
                    yield from r
            yield t.get("note", "")


class Refs:
    def __init__(self, blocks, supp=False):
        self.labels, self.cites = {}, {}
        sec = tab = fig = eq = 0
        for b in blocks:
            if b[0] == "h1" and b[2]:
                sec += 1
                self.labels[b[2]] = f"Section {roman(sec)}"
            elif b[0] == "table":
                tab += 1
                self.labels[b[1]["id"]] = f"Table {b[1]['id']}" if supp else f"Table {roman(tab)}"
            elif b[0] == "fig":
                fig += 1
                self.labels[b[4]] = f"Fig. S{fig}" if supp else f"Fig. {fig}"
            elif b[0] == "eq":
                eq += 1
                self.labels[b[2]] = f"({eq})"
        for text in all_text(blocks):
            for group in re.findall(r"\[@([^\]]+)\]", text):
                for k in group.split(","):
                    self.cites.setdefault(k.strip(), len(self.cites) + 1)

    def cite(self, group):
        nums = sorted(self.cites[k.strip()] for k in group.split(","))
        out, i = [], 0
        while i < len(nums):
            j = i
            while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
                j += 1
            out.append(f"[{nums[i]}]–[{nums[j]}]" if j - i >= 2 else ", ".join(f"[{n}]" for n in nums[i:j + 1]))
            i = j + 1
        return ", ".join(out)


# ------------------------------------------------------------------ docx helpers
TOKEN = re.compile(r"(\[\[.+?\|.+?\]\]|\*\*.+?\*\*|\*.+?\*|_\{.+?\}|\^\{.+?\}|\[@[^\]]+\]|\{(?:tab|fig|eq|sec):[^}]+\}|\[PLACEHOLDER:[^\]]+\])")


def set_font(run, size, bold=None, italic=None, color=None):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def hyperlink(par, text, url, size):
    rid = par.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), rid)
    run = par.add_run(text)
    set_font(run, size, color=RGBColor(0x1F, 0x4E, 0x8C))
    run.font.underline = True
    link.append(run._r)
    par._p.append(link)


def add_rich(par, text, size, refs, bold=False, italic=False):
    for tok in TOKEN.split(text):
        if not tok:
            continue
        b, i, sub, sup, color = bold, italic, False, False, None
        if tok.startswith("[[") and tok.endswith("]]"):
            hyperlink(par, *tok[2:-2].split("|", 1), size)
            continue
        if tok.startswith("**") and tok.endswith("**"):
            add_rich(par, tok[2:-2], size, refs, bold=True, italic=italic)
            continue
        if tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            add_rich(par, tok[1:-1], size, refs, bold=bold, italic=True)
            continue
        if tok.startswith("_{"):
            tok, sub, i = tok[2:-1], True, italic
        elif tok.startswith("^{"):
            tok, sup = tok[2:-1], True
        elif tok.startswith("[@"):
            tok = refs.cite(tok[2:-1])
        elif re.fullmatch(r"\{(tab|fig|eq|sec):[^}]+\}", tok) or re.fullmatch(r"\{S\d+\}", tok):
            tok = refs.labels[tok[1:-1]]
        elif tok.startswith("[PLACEHOLDER"):
            color = RED
        r = par.add_run(tok.replace("'", "\u2019"))
        set_font(r, size, bold=b, italic=i, color=color)
        if sub:
            r.font.subscript = True
        if sup:
            r.font.superscript = True
    return par


def fmt(par, size=BODY, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=3, indent=None, keep=False, line=1.0):
    pf = par.paragraph_format
    pf.alignment = align
    pf.space_before, pf.space_after = Pt(before), Pt(after)
    pf.line_spacing = line
    if indent is not None:
        pf.first_line_indent = Cm(indent)
    pf.keep_with_next = keep
    pf.widow_control = True
    return par


def cell_border(cell, **edges):
    tcPr = cell._tc.get_or_add_tcPr()
    b = tcPr.find(qn("w:tcBorders"))
    if b is None:
        b = OxmlElement("w:tcBorders")
        tcPr.append(b)
    for edge, size in edges.items():
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), str(size))
        e.set(qn("w:color"), "000000")
        b.append(e)


def no_table_borders(table):
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "nil")
        b.append(e)
    tblPr.append(b)


def cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    c = OxmlElement("w:cantSplit")
    trPr.append(c)


def page_number_footer(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if kind:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), kind)
            r._r.append(fc)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = text
            r._r.append(it)
    set_font(r, 9)


def new_doc():
    doc = Document()
    s = doc.sections[0]
    s.page_height, s.page_width = Cm(29.7), Cm(21.0)
    s.left_margin = s.right_margin = s.top_margin = Cm(2.0)
    s.bottom_margin = Cm(2.0)
    s.footer_distance = Cm(1.0)
    st = doc.styles["Normal"]
    st.font.name = FONT
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    st.font.size = Pt(BODY)
    page_number_footer(s)
    return doc


def heading1(doc, text, num, size=11.5):
    p = fmt(doc.add_paragraph(), align=WD_ALIGN_PARAGRAPH.CENTER, before=10, after=5, keep=True)
    r = p.add_run(f"{num}. {text}" if num else text)
    set_font(r, size, bold=True)
    r.font.small_caps = True
    return p


def heading2(doc, text, letter):
    p = fmt(doc.add_paragraph(), align=WD_ALIGN_PARAGRAPH.LEFT, before=6, after=3, keep=True)
    r = p.add_run(f"{letter}. {text}")
    set_font(r, BODY, italic=True)
    return p


def equation(doc, mathml, label):
    p = fmt(doc.add_paragraph(), before=3, after=3)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W / 2), WD_TAB_ALIGNMENT.CENTER)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
    set_font(p.add_run("\t"), BODY)
    omml = XSL(etree.fromstring(mathml.encode("utf-8"))).getroot()
    p._p.append(omml)
    set_font(p.add_run(f"\t{label}"), BODY)


def figure(doc, refs, file, width, caption, label):
    p = fmt(doc.add_paragraph(), align=WD_ALIGN_PARAGRAPH.CENTER, before=6, after=2, keep=True)
    p.add_run().add_picture(str(HERE / "figures" / file), width=Cm(width))
    c = fmt(doc.add_paragraph(), size=CAPTION, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=8)
    set_font(c.add_run(f"{refs.labels[label]}. "), CAPTION)
    add_rich(c, caption, CAPTION, refs)


def table(doc, refs, spec):
    cap = fmt(doc.add_paragraph(), align=WD_ALIGN_PARAGRAPH.CENTER, before=8, after=0, keep=True)
    r = cap.add_run(refs.labels[spec["id"]].upper())
    set_font(r, CAPTION)
    r.font.small_caps = True
    t2 = fmt(doc.add_paragraph(), align=WD_ALIGN_PARAGRAPH.CENTER, after=3, keep=True)
    set_font(t2.add_run(spec["title"]), CAPTION)
    panels = spec.get("panels", [spec])
    for pi, panel in enumerate(panels):
        if "panels" in spec:
            pt = fmt(doc.add_paragraph(), align=WD_ALIGN_PARAGRAPH.LEFT, before=3 if pi else 0, after=1, keep=True)
            set_font(pt.add_run(panel["title"]), TABLE, italic=True)
        rows = [panel["header"]] + panel["rows"]
        size, long = spec.get("size", TABLE), len(panel["rows"]) > 24
        widths = panel["widths"]
        scale = min(1.0, TEXT_W / sum(widths))
        align = panel.get("align", "l" * len(widths))
        tb = doc.add_table(rows=len(rows), cols=len(widths))
        tb.alignment = WD_TABLE_ALIGNMENT.CENTER
        tb.autofit = False
        no_table_borders(tb)
        for ri, row in enumerate(rows):
            cant_split(tb.rows[ri])
            if ri == 0:
                h = OxmlElement("w:tblHeader")
                tb.rows[0]._tr.get_or_add_trPr().append(h)
            for ci, val in enumerate(row):
                cell = tb.cell(ri, ci)
                cell.width = Cm(widths[ci] * scale)
                par = cell.paragraphs[0]
                a = {"l": WD_ALIGN_PARAGRAPH.LEFT, "c": WD_ALIGN_PARAGRAPH.CENTER, "r": WD_ALIGN_PARAGRAPH.RIGHT}[align[ci]]
                fmt(par, size=size, align=a, after=0, line=1.0, keep=(ri < 2 if long else ri < len(rows) - 1 or (pi < len(panels) - 1 and len(panels) * len(rows) < 30)))
                add_rich(par, val, size, refs, bold=(ri == 0))
                edges = {}
                if ri == 0:
                    edges.update(top=8, bottom=4)
                if ri == len(rows) - 1:
                    edges.update(bottom=8)
                if edges:
                    cell_border(cell, **edges)
    if spec.get("note"):
        n = fmt(doc.add_paragraph(), align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=2, after=8, line=1.0)
        add_rich(n, spec["note"], 8.5, refs)
    else:
        fmt(doc.add_paragraph(), after=4)


def render(doc, blocks, refs):
    sec = 0
    letter = 0
    for b in blocks:
        kind = b[0]
        if kind == "h1":
            sec += 1
            letter = 0
            heading1(doc, b[1], roman(sec))
        elif kind == "h1n":
            heading1(doc, b[1], None)
        elif kind == "h2":
            letter += 1
            heading2(doc, b[1], chr(64 + letter))
        elif kind == "p":
            noind = len(b) > 2 and b[2] == "noindent"
            add_rich(fmt(doc.add_paragraph(), indent=None if noind else 0.5), b[1], BODY, refs)
        elif kind == "list":
            for item in b[1]:
                p = fmt(doc.add_paragraph(), after=3)
                p.paragraph_format.left_indent = Cm(0.9)
                p.paragraph_format.first_line_indent = Cm(-0.4)
                set_font(p.add_run("•\u2002"), BODY)
                add_rich(p, item, BODY, refs)
        elif kind == "eq":
            equation(doc, b[1], refs.labels[b[2]])
        elif kind == "fig":
            figure(doc, refs, b[1], b[2], b[3], b[4])
        elif kind == "table":
            table(doc, refs, b[1])


def build_main(CM=CM, out_name="revised_manuscript"):
    refs = Refs(CM.BLOCKS)
    doc = new_doc()
    t = fmt(doc.add_paragraph(), align=WD_ALIGN_PARAGRAPH.CENTER, after=10, line=1.0)
    set_font(t.add_run(CM.TITLE), 19, bold=True)
    for name, aff, extra in CM.AUTHORS:
        p = fmt(doc.add_paragraph(), align=WD_ALIGN_PARAGRAPH.CENTER, after=0, line=1.0)
        add_rich(p, f"[PLACEHOLDER: {name[14:-1]}]" if name.startswith("[PLACEHOLDER") else name, BODY, refs)
        if name.startswith("[PLACEHOLDER"):
            for r in p.runs:
                r.bold = True
        else:
            p.runs[0].bold = True
        a = fmt(doc.add_paragraph(), align=WD_ALIGN_PARAGRAPH.CENTER, after=0 if extra else 8, line=1.0)
        set_font(a.add_run(aff), SMALL, italic=True)
        if extra:
            e = fmt(doc.add_paragraph(), align=WD_ALIGN_PARAGRAPH.CENTER, after=8, line=1.0)
            add_rich(e, extra, SMALL, refs)
    ab = fmt(doc.add_paragraph(), after=4, line=1.0)
    ab.paragraph_format.left_indent = ab.paragraph_format.right_indent = Cm(0.6)
    set_font(ab.add_run("Abstract\u2014"), SMALL, bold=True, italic=True)
    add_rich(ab, CM.ABSTRACT, SMALL, refs, bold=False)
    kw = fmt(doc.add_paragraph(), after=10, line=1.0)
    kw.paragraph_format.left_indent = kw.paragraph_format.right_indent = Cm(0.6)
    set_font(kw.add_run("Index Terms\u2014"), SMALL, bold=True, italic=True)
    set_font(kw.add_run(CM.KEYWORDS + "."), SMALL)
    render(doc, CM.BLOCKS, refs)
    heading1(doc, "References", None)
    bib = parse_bib(HERE / "refs.bib")
    missing = [k for k in refs.cites if k not in bib]
    if missing:
        sys.exit(f"citations without a bib entry: {missing}")
    for key, n in sorted(refs.cites.items(), key=lambda kv: kv[1]):
        p = fmt(doc.add_paragraph(), align=WD_ALIGN_PARAGRAPH.LEFT, after=2, line=1.0)
        p.paragraph_format.left_indent = Cm(0.9)
        p.paragraph_format.first_line_indent = Cm(-0.9)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(0.9))
        set_font(p.add_run(f"[{n}]\t"), REF)
        ref = ieee(key, *bib[key])
        m = re.search(r"(https?://\S+|(?<=doi: )10\.\S+?)(\.?)$", ref)
        if m:
            add_rich(p, ref[:m.start()], REF, refs)
            hyperlink(p, m.group(1), m.group(1) if m.group(1).startswith("http") else "https://doi.org/" + m.group(1), REF)
            add_rich(p, m.group(2), REF, refs)
        else:
            add_rich(p, ref, REF, refs)
    out = OUT / f"{out_name}.docx"
    doc.save(out)
    unused = sorted(set(bib) - set(refs.cites))
    print(f"main: {len(refs.cites)} references cited; uncited bib entries: {unused or 'none'}")
    return out


def build_supp():
    refs = Refs(CS.BLOCKS, supp=True)
    doc = new_doc()
    t = fmt(doc.add_paragraph(), align=WD_ALIGN_PARAGRAPH.CENTER, after=4, line=1.0)
    set_font(t.add_run(CS.TITLE), 17, bold=True)
    s = fmt(doc.add_paragraph(), align=WD_ALIGN_PARAGRAPH.CENTER, after=12, line=1.0)
    set_font(s.add_run(CS.SUBTITLE), BODY, italic=True)
    sec = 0
    for b in CS.BLOCKS:
        if b[0] == "h1":
            sec += 1
            heading1(doc, b[1], f"S{sec}")
        elif b[0] == "p":
            noind = len(b) > 2 and b[2] == "noindent"
            add_rich(fmt(doc.add_paragraph(), indent=None if noind else 0.5), b[1], BODY, refs)
        elif b[0] == "table":
            table(doc, refs, b[1])
        elif b[0] == "fig":
            figure(doc, refs, b[1], b[2], b[3], b[4])
    out = OUT / "revised_supplementary_material.docx"
    doc.save(out)
    print("supplement:", out.name)
    return out


def to_pdf(paths):
    import win32com.client as win32
    word = win32.DispatchEx("Word.Application")
    word.Visible = False
    try:
        for p in paths:
            d = word.Documents.Open(str(p))
            d.Fields.Update()
            d.Repaginate()
            d.ExportAsFixedFormat(str(p.with_suffix(".pdf")), 17)
            d.Close(False)
    finally:
        word.Quit()


if __name__ == "__main__":
    docs = [build_main(), build_supp()]
    to_pdf(docs)
    import fitz
    for d in docs:
        pdf = fitz.open(str(d.with_suffix(".pdf")))
        print(d.with_suffix(".pdf").name, "pages:", pdf.page_count)
