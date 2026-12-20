"""Build the files for the International Journal of Oil, Gas and Coal Technology.

usage (from this folder): "C:/Program Files/Python311/python.exe" build_ijogct.py      (needs MS Word; reuses Revision_2026-12-20/manuscript/build.py and build_tex.py)
Outputs, one folder up: Manuscript_anonymous.{docx,pdf,tex}, Manuscript_anonymous_Overleaf.zip, Supplementary_anonymous.{docx,pdf}
Order required by Inderscience: title, abstract, keywords, text, declarations, references, tables, figures. No author names, also not in the file properties.
"""
import re
import sys
import warnings
import zipfile
from datetime import datetime
from pathlib import Path

warnings.filterwarnings("ignore")
import harvard as H  # noqa: E402
import build as B  # noqa: E402
import build_tex as X  # noqa: E402
import content_supp as CS  # noqa: E402
import content_ijogct as C  # noqa: E402
import pymupdf  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
B.OUT, B.HERE = OUT, HERE
B.BODY, B.TABLE, B.CAPTION, B.TEXT_W = 12, 10, 11, 16.0
FLOATS = [b for b in C.BLOCKS if b[0] == "table"] + [b for b in C.BLOCKS if b[0] == "fig"]
TEXT = [b for b in C.BLOCKS if b[0] not in ("table", "fig")]
J, L, CEN = B.WD_ALIGN_PARAGRAPH.JUSTIFY, B.WD_ALIGN_PARAGRAPH.LEFT, B.WD_ALIGN_PARAGRAPH.CENTER


class Refs:
    def __init__(self, blocks):
        self.labels, self.keys, n = {}, set(), {"h1": 0, "table": 0, "fig": 0, "eq": 0}
        for b in blocks:
            if b[0] in n:
                n[b[0]] += 1
                lab = b[2] if b[0] in ("h1", "eq") else b[1]["id"] if b[0] == "table" else b[4]
                self.labels[lab] = {"h1": "Section %d", "table": "Table %d", "fig": "Figure %d", "eq": "(%d)"}[b[0]] % n[b[0]]
        for text in B.all_text(blocks):
            for g in re.findall(r"\[@([^\]]+)\]", text):
                self.keys.update(k.strip() for k in g.lstrip("@").split(","))

    cite = staticmethod(H.cite)


REFS = Refs(C.BLOCKS)
KEYS = sorted(REFS.keys, key=H.sort_key)


def head(doc, text, level):
    p = B.fmt(doc.add_paragraph(), align=L, before=12 if level == 1 else 8, after=4, keep=True)
    B.set_font(p.add_run(text), 13 if level == 1 else 12, bold=level == 1, italic=level == 2)


def table(doc, spec):
    p = B.fmt(doc.add_paragraph(), align=L, after=4, keep=True)
    p.paragraph_format.page_break_before = True
    B.set_font(p.add_run(REFS.labels[spec["id"]] + "\u2002"), 12, bold=True)
    B.add_rich(p, spec["title"], 12, REFS)
    panels = spec.get("panels", [spec])
    for pi, panel in enumerate(panels):
        if "panels" in spec:
            q = B.fmt(doc.add_paragraph(), align=L, before=10 if pi else 0, after=2, keep=True)
            B.set_font(q.add_run(panel["title"]), 11, italic=True)
        rows, widths = [panel["header"]] + panel["rows"], panel["widths"]
        scale, align = B.TEXT_W / sum(widths), panel.get("align", "l" * len(widths))
        tb = doc.add_table(rows=len(rows), cols=len(widths))
        tb.alignment, tb.autofit = B.WD_TABLE_ALIGNMENT.CENTER, False
        B.no_table_borders(tb)
        mar = B.OxmlElement("w:tblCellMar")
        for side in ("left", "right"):
            e = B.OxmlElement(f"w:{side}")
            e.set(B.qn("w:w"), "50")
            e.set(B.qn("w:type"), "dxa")
            mar.append(e)
        tb._tbl.tblPr.append(mar)
        for ri, row in enumerate(rows):
            B.cant_split(tb.rows[ri])
            for ci, val in enumerate(row):
                cell = tb.cell(ri, ci)
                cell.width = B.Cm(widths[ci] * scale)
                par = B.fmt(cell.paragraphs[0], align={"l": L, "c": CEN, "r": B.WD_ALIGN_PARAGRAPH.RIGHT}[align[ci]], before=1, after=1, keep=ri < len(rows) - 1)
                B.add_rich(par, val, B.TABLE, REFS, bold=ri == 0)
                edges = {**({"top": 8, "bottom": 4} if ri == 0 else {}), **({"bottom": 8} if ri == len(rows) - 1 else {})}
                if edges:
                    B.cell_border(cell, **edges)
    if spec.get("note"):
        B.add_rich(B.fmt(doc.add_paragraph(), align=J, before=4), "Notes: " + spec["note"], 10, REFS)


def anonymise(doc, title):
    cp = doc.core_properties
    cp.author = cp.last_modified_by = cp.comments = cp.category = cp.keywords = cp.subject = ""
    cp.title = title
    cp.created = cp.modified = datetime(2026, 12, 20)


def manuscript():
    doc = B.new_doc()
    s = doc.sections[0]
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = B.Cm(2.5)
    B.set_font(B.fmt(doc.add_paragraph(), align=L, after=12).add_run(C.TITLE), 18, bold=True)
    for name, text in (("Abstract: ", C.ABSTRACT), ("Keywords: ", C.KEYWORDS + ".")):
        p = B.fmt(doc.add_paragraph(), after=8)
        B.set_font(p.add_run(name), 12, bold=True)
        B.add_rich(p, text, 12, REFS)
    sec = sub = 0
    for b in TEXT:
        if b[0] == "h1":
            sec, sub = sec + 1, 0
            head(doc, f"{sec}\u2002{b[1]}", 1)
        elif b[0] == "h2":
            sub += 1
            head(doc, f"{sec}.{sub}\u2002{b[1]}", 2)
        elif b[0] == "h1n":
            head(doc, b[1], 1)
        else:
            B.render(doc, [b], REFS)
    head(doc, "References", 1)
    for k in KEYS:
        p = B.fmt(doc.add_paragraph(), align=L, after=4)
        p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = B.Cm(0.8), B.Cm(-0.8)
        a, url, z = H.reference(k)
        B.add_rich(p, a, 11, REFS)
        if url:
            B.hyperlink(p, url.replace("https://doi.org/", ""), url, 11)
            B.add_rich(p, z, 11, REFS)
    for b in FLOATS:
        if b[0] == "table":
            table(doc, b[1])
        else:
            p = B.fmt(doc.add_paragraph(), align=CEN, after=6, keep=True)
            p.paragraph_format.page_break_before = True
            p.add_run().add_picture(str(HERE / "figures" / b[1]), width=B.Cm(b[2]))
            q = B.fmt(doc.add_paragraph(), align=J)
            B.set_font(q.add_run(REFS.labels[b[4]] + "\u2002"), 12, bold=True)
            B.add_rich(q, b[3], 12, REFS)
    anonymise(doc, C.TITLE)
    path = OUT / "Manuscript_anonymous.docx"
    doc.save(path)
    return path


def uk(x):
    """Title, spelling, currency and anonymity of the supplement."""
    if isinstance(x, str):
        for a, b in (("Conformalized", "Conformalised"), ("conformalized", "conformalised"), ("compiled by the first author", "compiled by one of the authors"), ("USD per", "US$ per"), ("Section IV-B", "Section 4.2")):
            x = x.replace(a, b)
        return re.sub(r"\bUSD (?=\d)", "US$", x)
    if isinstance(x, (list, tuple)):
        return type(x)(uk(v) for v in x)
    return {k: v if k == "key" else uk(v) for k, v in x.items()} if isinstance(x, dict) else x


def supplement():
    from docx import Document
    CS.SUBTITLE, CS.BLOCKS = C.TITLE, uk(CS.BLOCKS)
    base = B.Refs

    class SuppRefs(base):
        def __init__(self, blocks, supp=True):
            super().__init__(blocks, supp)
            self.labels = {k: v.replace("Fig. ", "Figure ") for k, v in self.labels.items()}
    B.Refs, B.HERE = SuppRefs, H.REV
    B.BODY, B.TABLE, B.CAPTION, B.TEXT_W = 10.5, 9, 9, 17.0
    tmp = B.build_supp()
    doc = Document(tmp)
    anonymise(doc, "Supplementary Material")
    path = OUT / "Supplementary_anonymous.docx"
    doc.save(path)
    tmp.unlink()
    return path


# ------------------------------------------------------------------ LaTeX
def tex(text):
    out = []
    for tok in X.TOKEN.split(text):
        if tok.startswith("[@@"):
            out.append(r"\citeyearpar{" + tok[3:-1] + "}")
        elif tok.startswith("[@"):
            out.append(r"\citep{" + ",".join(H.ordered(tok[2:-1])) + "}")
        elif tok.startswith("**") and len(tok) > 4:
            out.append(r"\textbf{" + tex(tok[2:-2]) + "}")
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            out.append(r"\emph{" + tex(tok[1:-1]) + "}")
        else:
            out.append(X_TEX(tok))
    return "".join(out)


def latex():
    global X_TEX
    X_TEX, X.tex = X.tex, tex
    X.REFNAME.update(fig="Figure~")
    X.UNI.update({"ü": r'\"{u}', "ö": r'\"{o}'})
    pre = X.PREAMBLE[:X.PREAMBLE.index(r"\titleformat{\section}")]
    pre = pre.replace("[11pt,a4paper]", "[12pt,a4paper]").replace("margin=2cm", "margin=2.5cm").replace("\\usepackage{cite}\n", "").replace(
        r"\usepackage{newtxtext,newtxmath}", "\\usepackage{newtxtext,newtxmath}\n\\usepackage[round,authoryear]{natbib}")
    pre += ("\\titleformat{\\section}{\\large\\bfseries}{\\thesection}{0.6em}{}\n\\titleformat{\\subsection}{\\normalsize\\itshape}{\\thesubsection}{0.6em}{}\n"
            "\\captionsetup{font=normalsize,labelfont=bf,labelsep=quad,justification=raggedright,singlelinecheck=false}\n\\setlength{\\bibhang}{0.8cm}\n\\urlstyle{same}\n"
            "\\hypersetup{pdfauthor={},pdftitle={" + C.TITLE + "},pdfcreator={},pdfproducer={}}\n")
    items = []
    for k in KEYS:
        a, url, z = H.reference(k)
        link = "" if not url else (r"\href{" + url.replace("%", r"\%") + r"}{\nolinkurl{" + url.replace("https://doi.org/", "") + "}}" if "doi.org" in url else r"\url{" + url + "}")
        items.append(r"\bibitem[" + "{" + tex(H.who(k)) + "}(" + H.year(k) + ")]{" + k + "} " + tex(a) + link + tex(z))
    floats = []
    for b in FLOATS:
        floats.append(X.body([b]).replace("[!htbp]", "[p]").replace(r"\footnotesize", r"\small", 1).replace(r"{\scriptsize ", r"{\footnotesize Notes: ") + "\n\\clearpage")
    text = "\n\n".join([pre, r"\begin{document}", r"\noindent{\LARGE\bfseries " + tex(C.TITLE) + r"\par}\vspace{12pt}", r"\noindent\textbf{Abstract:} " + tex(C.ABSTRACT),
                        r"\medskip\noindent\textbf{Keywords:} " + tex(C.KEYWORDS) + ".", X.body(TEXT),
                        "\\begin{thebibliography}{" + str(len(items)) + "}\n\\setlength{\\itemsep}{3pt}\n" + "\n".join(items) + "\n\\end{thebibliography}", r"\clearpage", *floats, r"\end{document}", ""])
    (OUT / "Manuscript_anonymous.tex").write_text(text, encoding="utf-8", newline="\n")
    figs = re.findall(r"\\includegraphics\[[^]]*\]\{([^}]+)\}", text)
    with zipfile.ZipFile(OUT / "Manuscript_anonymous_Overleaf.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("main.tex", text)
        for g in figs:
            z.write(HERE / "figures" / g, f"figures/{g}")
    rest = sorted(set(re.findall(r"[^\x00-\x7f]", text)))
    print("LaTeX written; figures", figs, "| non-ASCII left:", rest or "none")


def check(pdfs):
    """Scrub the PDF properties, then look for names and links that would identify the authors."""
    bad = re.compile(r"mashrapov|imanbek|\biman\b|mekuria|remudin|chebsi|hussein|ala-too|alatoo|github|zenodo|25446051|6302713|4542086|c560ead", re.I)
    ok = True
    for p in pdfs:
        d = pymupdf.open(p)
        d.set_metadata({"title": d.metadata.get("title") or ""})
        d.del_xml_metadata()
        tmp = p.with_name(p.stem + "_tmp.pdf")
        d.save(tmp, garbage=3, deflate=True)
        d.close()
        tmp.replace(p)
        d = pymupdf.open(p)
        text = "".join(q.get_text() + " ".join(k.get("uri", "") for k in q.get_links()) for q in d)
        parts = [text, str(d.metadata)]
        with zipfile.ZipFile(p.with_suffix(".docx")) as z:
            parts += [z.read(n).decode("utf-8", "ignore") for n in z.namelist() if n.endswith((".xml", ".rels"))]
        hits = sorted({m.group(0) for t in parts for m in bad.finditer(t)})
        ok &= not hits
        print(f"{p.name}: {d.page_count} pages, metadata { {k: v for k, v in d.metadata.items() if v} }, identifying text: {hits or 'none'}")
    hits = bad.findall((OUT / "Manuscript_anonymous.tex").read_text(encoding="utf-8"))
    print("tex identifying text:", hits or "none")
    return ok and not hits


if __name__ == "__main__":
    latex()
    docs = [manuscript(), supplement()]
    B.to_pdf(docs)
    ok = check([d.with_suffix(".pdf") for d in docs])
    words = sum(len(re.sub(r"\[@[^\]]+\]", lambda m: H.cite(m.group(0)[2:-1]), t).split()) for b in TEXT if b[0] in ("p", "list") for t in ([b[1]] if b[0] == "p" else b[1]))
    left = re.findall(r"\[PLACEHOLDER:[^\]]+\]", " ".join(B.all_text(C.BLOCKS)))
    print(f"abstract {len(C.ABSTRACT.split())} words (limit: under 150); text {words} words (5,000-7,000); keywords {len(C.KEYWORDS.split(';'))}; references {len(KEYS)}; tables and figures {len(FLOATS)}")
    print("NOT READY TO SUBMIT, open placeholders:" if left else "no placeholders left", *left, sep="\n  ")
    sys.exit(0 if ok else 1)
