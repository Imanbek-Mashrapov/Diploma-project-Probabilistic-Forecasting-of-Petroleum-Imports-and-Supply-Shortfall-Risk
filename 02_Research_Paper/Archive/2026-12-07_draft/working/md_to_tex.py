"""Convert working/paper_final.md + working/appendix.md into ../Final/Research_Paper_Final.tex (AIU thesis-template layout).

usage: python md_to_tex.py      then compile with tectonic (XeTeX): tectonic -X compile Research_Paper_Final.tex
Layout: report class, A4, 2.5 cm margins, TeX Gyre Pagella (Palatino, as in the AIU LaTeX template) 12 pt, 1.5 spacing,
justified, 1.25 cm indent; centred "Chapter N" headings; roman front matter, arabic from Chapter 1; Appendix before References.
"""
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUTDIR = HERE.parent / "Final"
FIGDIR = OUTDIR / "figures"
DATE = "December 7, 2026"

EQUATIONS = [  # LaTeX for the seven displayed equations, in order of appearance
    r"\mathrm{HHI}_{i,t} = \sum_{k} s_{k,i,t}^{2}",
    r"z_{i,\tau,h} = \log\left(1 + y_{i,\tau+h}\right) - \ell_{i,\tau}",
    r"L_{q}\left(y, f_{q}\right) = \max\left\{ q\,(y - f_{q}),\; (q - 1)\,(y - f_{q}) \right\}",
    r"s = \max\left\{ f_{\mathrm{lo}} - z,\; z - f_{\mathrm{hi}} \right\}",
    r"S_{i,t} = \mathbf{1}\left[ Q_{i,t} / B_{i,t} < 0.75 \right]",
    r"p_{i,\tau} = \Pr\left( Q_{i,\tau+3} < 0.75\, B_{i,\tau+3} \mid \text{information at } \tau \right)",
    r"\mathrm{MASE} = \frac{1}{n} \sum_{c=1}^{n} \frac{\left| y_{c} - f_{c}(0.5) \right|}{d_{i(c)}}",
]
INLINE = [  # linear notation in running text -> math (exact phrases)
    ("where s(k,i,t) is supplier k's share of the mass imported by series i over the twelve months to t.",
     r"where $s_{k,i,t}$ is supplier $k$'s share of the mass imported by series $i$ over the twelve months to $t$."),
    ("where y is mass in tonnes, tau the forecast origin, h the horizon in months and l the mean",
     r"where $y$ is mass in tonnes, $\tau$ the forecast origin, $h$ the horizon in months and $\ell$ the mean"),
    ("where y is the outcome and f(q) the forecast quantile.", r"where $y$ is the outcome and $f_{q}$ the forecast quantile."),
    ("At origin tau the conformity scores", r"At origin $\tau$ the conformity scores"),
    ("where B(i,tau+3) is the baseline of months tau+1 to tau+3 computed from data visible at tau.",
     r"where $B_{i,\tau+3}$ is the baseline of months $\tau+1$ to $\tau+3$ computed from data visible at $\tau$."),
    ("where d(i) is the in-sample mean absolute seasonal difference of series i,",
     r"where $d_{i}$ is the in-sample mean absolute seasonal difference of series $i$,"),
    ("For series i and month t, let Q be the mean of recorded imports over months t-2 to t and B a seasonal baseline,",
     r"For series $i$ and month $t$, let $Q$ be the mean of recorded imports over months $t-2$ to $t$ and $B$ a seasonal baseline,"),
]

URL_RE = re.compile(r"https?://\S+")
SPECIAL = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
           "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}


def esc(s):
    return "".join(SPECIAL.get(ch, ch) for ch in s)


def inline(text):
    """Escape and convert **bold**, *italic*, URLs, quotes and pre-mapped math to LaTeX."""
    math, urls = [], []

    def keep_math(m):
        math.append(m.group(0)); return f"\x00M{len(math) - 1}\x00"
    for a, b in INLINE:
        if a in text:
            text = text.replace(a, b)
    text = re.sub(r"\$[^$]+\$", keep_math, text)

    def keep_url(m):
        u, tail = m.group(0), ""
        while u and (u[-1] in ".,;" or (u[-1] == ")" and u.count("(") < u.count(")"))):
            tail = u[-1] + tail; u = u[:-1]
        urls.append(u); return f"\x00U{len(urls) - 1}\x00" + tail
    text = URL_RE.sub(keep_url, text)
    parts = re.split(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*)", text)
    out = []
    for p in parts:
        if p.startswith("**") and p.endswith("**"):
            out.append(r"\textbf{" + esc(p[2:-2]) + "}")
        elif p.startswith("*") and p.endswith("*") and len(p) > 2:
            out.append(r"\emph{" + esc(p[1:-1]) + "}")
        else:
            out.append(esc(p))
    s = "".join(out)
    s = re.sub(r'"([^"]+)"', r"``\1''", s)
    s = s.replace("“", "``").replace("”", "''")
    s = re.sub(r"(?<=\d) - (?=\d)", "--", s)
    s = re.sub(r"\x00U(\d+)\x00", lambda m: r"\url{" + urls[int(m.group(1))] + "}", s)
    s = re.sub(r"\x00M(\d+)\x00", lambda m: math[int(m.group(1))], s)
    return s


def table_rows(block):
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in block]
    return [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]


def tex_table(caption, rows, appendix):
    ncol = max(len(r) for r in rows)
    size = r"\footnotesize" if appendix else r"\small"
    # column widths proportional to content (tabularx \hsize factors must sum to the number of X columns)
    lens = []
    for j in range(ncol):
        cells = [len(r[j]) if j < len(r) else 0 for r in rows]
        longest = max(len(re.sub(r"[*]", "", w)) for r in rows for w in (r[j].split() if j < len(r) and r[j] else [""]))
        lens.append(max(4.0, (sum(cells) / len(cells)) ** 0.75, 1.15 * longest))
    tot = sum(lens)
    spec = "@{}" + "".join(r">{\raggedright\arraybackslash\hsize=" + f"{ncol * w / tot:.3f}" + r"\hsize}X" for w in lens) + "@{}"
    cap = re.sub(r"^Table [A-F]?\d+\.\s*", "", caption or "")
    head = " & ".join(r"\textbf{" + inline(c) + "}" for c in rows[0] + [""] * (ncol - len(rows[0]))) + r" \\"
    body = "\n".join(" & ".join(inline(c) for c in r + [""] * (ncol - len(r))) + r" \\" for r in rows[1:])
    return "\n".join([
        r"\begingroup" + size + r"\setstretch{1.0}\setlength{\tabcolsep}{4pt}\renewcommand{\arraystretch}{1.2}",
        r"\begin{xltabular}{\textwidth}{" + spec + "}",
        r"\caption{" + inline(cap) + r"}\\",
        r"\toprule", head, r"\midrule", r"\endfirsthead",
        r"\multicolumn{" + str(ncol) + r"}{@{}l}{\textit{Table \thetable\ (continued)}}\\", r"\toprule", head, r"\midrule", r"\endhead",
        r"\bottomrule", r"\endlastfoot",
        body,
        r"\end{xltabular}", r"\endgroup", ""])


def tex_figure(caption, path):
    src = (REPO / path).resolve()
    FIGDIR.mkdir(parents=True, exist_ok=True)
    dst = FIGDIR / src.name
    shutil.copy2(src, dst)
    width = "0.95" if "framework" in src.name or "workflow" in src.name else "0.72"
    cap = re.sub(r"^Figure \d+\.\s*", "", caption)
    return "\n".join([r"\begin{figure}[H]", r"\centering", rf"\includegraphics[width={width}\textwidth]{{figures/{dst.name}}}",
                      r"\caption{" + inline(cap) + "}", r"\end{figure}", ""])


def body(lines, mode="main"):
    out, i, n, caption, eq, letter = [], 0, len(lines), None, [0], None
    while i < n:
        l = lines[i].rstrip()
        if not l.strip():
            i += 1; continue
        if l.startswith("# "):
            title = l[2:].strip()
            m = re.match(r"^(\d+)\s+(.*)$", title)
            if m:
                out.append(r"\chapter{" + inline(m.group(2)) + "}")
            elif title == "Appendix":
                out += [r"\chapter*{Appendix}", r"\addcontentsline{toc}{chapter}{Appendix}", r"\markboth{Appendix}{Appendix}"]
            elif title == "References":
                out += [r"\chapter*{References}", r"\addcontentsline{toc}{chapter}{References}"]
                mode = "refs"
            else:
                out += [r"\section*{" + inline(title) + "}", r"\addcontentsline{toc}{section}{" + inline(title) + "}"]
            i += 1; continue
        if l.startswith("## "):
            title = l[3:].strip()
            m = re.match(r"^Appendix ([A-F])\.\s*(.*)$", title)
            if m:
                letter = m.group(1)
                out += [r"\section*{" + inline(title) + "}", r"\addcontentsline{toc}{section}{" + inline(title) + "}",
                        r"\setcounter{table}{0}", r"\renewcommand{\thetable}{" + letter + r"\arabic{table}}", r"\renewcommand{\theHtable}{apx" + letter + r".\arabic{table}}"]
            else:
                out.append(r"\section{" + inline(re.sub(r"^\d+\.\d+\s+", "", title)) + "}")
            i += 1; continue
        if l.startswith("### "):
            out.append(r"\subsection*{" + inline(l[4:].strip()) + "}"); i += 1; continue
        m = re.match(r"^!\[(.*)\]\((.*)\)\s*$", l)
        if m:
            out.append(tex_figure(m.group(1), m.group(2))); i += 1; continue
        if re.match(r"^Table [A-F]?\d+\.", l):
            caption = l; i += 1
            while i < n and not lines[i].strip():
                i += 1
            continue
        if l.lstrip().startswith("|"):
            block = []
            while i < n and lines[i].lstrip().startswith("|"):
                block.append(lines[i]); i += 1
            out.append(tex_table(caption, table_rows(block), mode == "appendix" or letter is not None)); caption = None
            continue
        if l.startswith("$$"):
            out += [r"\begin{equation}", EQUATIONS[eq[0]], r"\end{equation}"]; eq[0] += 1
            i += 1; continue
        if re.match(r"^\s*([-*]|\d+\.)\s+", l):
            env = "enumerate" if re.match(r"^\s*\d+\.", l) else "itemize"
            out.append(r"\begin{" + env + "}[leftmargin=1.25cm,itemsep=2pt,topsep=4pt]")
            while i < n and re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]):
                out.append(r"\item " + inline(re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[i]))); i += 1
            out.append(r"\end{" + env + "}"); continue
        buf = [l.strip()]; i += 1
        while i < n and lines[i].strip() and not re.match(r"^(#|\||!\[|\$\$|\s*([-*]|\d+\.)\s|Table [A-F]?\d+\.)", lines[i]):
            buf.append(lines[i].strip()); i += 1
        text = inline(" ".join(buf))
        if mode == "refs":
            out.append(r"{\small\setstretch{1.0}\noindent\hangindent=1cm\hangafter=1 " + text + r"\par}\smallskip")
        elif mode == "appendix":
            out.append(r"{\setstretch{1.15}" + text + r"\par}" + "\n")
        else:
            out.append(text + "\n")
    if eq[0] and eq[0] != len(EQUATIONS):
        raise SystemExit(f"equation count mismatch: {eq[0]} in text, {len(EQUATIONS)} mapped")
    return out


PREAMBLE = r"""% Compiles with pdfLaTeX (Overleaf default), XeLaTeX or LuaLaTeX. Font: Palatino, as in the AIU thesis template.
\documentclass[12pt,a4paper,oneside]{report}
\usepackage[a4paper,margin=2.5cm,headheight=15pt]{geometry}
\usepackage{iftex}
\ifPDFTeX
  \usepackage[T1]{fontenc}
  \usepackage[utf8]{inputenc}
  \usepackage{amsmath}
  \usepackage{newpxtext}
  \usepackage{newpxmath}
\else
  \usepackage{amsmath}
  \usepackage{fontspec}
  \usepackage{unicode-math}
  \setmainfont{texgyrepagella}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,ItalicFont=*-italic,BoldItalicFont=*-bolditalic]
  \setmathfont{texgyrepagella-math.otf}
\fi
\usepackage[english]{babel}
\usepackage{setspace}
\usepackage{graphicx}
\usepackage{float}
\usepackage{array,booktabs,xltabular}
\usepackage[font=small,labelfont=bf,labelsep=period,justification=centering]{caption}
\captionsetup[table]{position=top,justification=raggedright,singlelinecheck=false,skip=4pt}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage{titlesec}
\usepackage{tocloft}
\usepackage{microtype}
\usepackage{xurl}
\setlength{\emergencystretch}{2.5em}
\usepackage[hidelinks]{hyperref}
\definecolor{aiured}{RGB}{139,16,16}
\hypersetup{colorlinks=true,linkcolor=aiured,urlcolor=aiured,citecolor=aiured}
\onehalfspacing
\setlength{\parindent}{1.25cm}
\setlength{\parskip}{0pt}
\renewcommand{\chaptername}{Chapter}
\titleformat{\chapter}[display]{\centering\normalfont\bfseries}{\Large\chaptertitlename\ \thechapter}{6pt}{\huge}
\titleformat{name=\chapter,numberless}[display]{\centering\normalfont\bfseries}{}{0pt}{\huge}
\titlespacing*{\chapter}{0pt}{0pt}{20pt}
\titleformat{\section}{\normalfont\fontsize{14}{17}\selectfont\bfseries\raggedright}{\thesection}{0.6em}{}
\titleformat{\subsection}{\normalfont\fontsize{12}{15}\selectfont\bfseries}{\thesubsection}{0.6em}{}
\titlespacing*{\section}{0pt}{12pt}{6pt}
\titlespacing*{\subsection}{0pt}{10pt}{4pt}
\renewcommand{\cftchapfont}{\bfseries}
\renewcommand{\cftchappagefont}{\bfseries}
\renewcommand{\cftchapleader}{\cftdotfill{\cftdotsep}}
\setlength{\cftbeforechapskip}{4pt}
\renewcommand{\cfttoctitlefont}{\normalfont\huge\bfseries}
\setcounter{tocdepth}{1}
\setcounter{secnumdepth}{1}
\counterwithout{table}{chapter}
\counterwithout{figure}{chapter}
\counterwithout{equation}{chapter}
\newcommand{\placeholder}[1]{\textcolor{aiured}{[#1]}}
\begin{document}
"""


def front(title, fm):
    aff = [inline(a.strip()) for a in fm.get("Authors and Affiliations", "").split("\n") if a.strip()]
    aff = [re.sub(r"\\\[(Supervisor name, title|e-mail)\\\]|\[(Supervisor name, title|e-mail)\]", lambda m: r"\placeholder{" + (m.group(1) or m.group(2)) + "}", a) for a in aff]
    abbr = table_rows([l for l in fm.get("List of Abbreviations", "").split("\n") if l.strip().startswith("|")])[1:]
    half = (len(abbr) + 1) // 2
    pairs = []
    for k in range(half):
        a = abbr[k]; b = abbr[k + half] if k + half < len(abbr) else ["", ""]
        pairs.append(rf"\textbf{{{inline(a[0])}}} & {inline(a[1])} & \textbf{{{inline(b[0])}}} & {inline(b[1])} \\")
    t = inline(title)
    return "\n".join([
        r"\pagenumbering{roman}",
        r"\begin{titlepage}", r"\centering", r"\vspace*{2.5cm}",
        r"{\Large\textcolor{aiured}{\textsc{Ala-Too International University}}\par}", r"\vspace{1.6cm}",
        r"\rule{\linewidth}{0.4pt}\par\vspace{0.4cm}", r"{\LARGE\bfseries " + t + r"\par}", r"\vspace{0.4cm}\rule{\linewidth}{0.4pt}\par",
        r"\vspace{1.4cm}",
        r"\begin{minipage}[t]{0.45\textwidth}\raggedright\emph{Author:}\\\textcolor{aiured}{Iman \textsc{Mashrapov}}\end{minipage}\hfill",
        r"\begin{minipage}[t]{0.45\textwidth}\raggedleft\emph{Supervisor:}\\\placeholder{Supervisor name, title}\end{minipage}",
        r"\vfill", r"{\large\emph{A research paper submitted for the diploma project}\par}", r"\vspace{0.3cm}",
        r"{\large\emph{in the}\par}", r"\vspace{0.3cm}", r"{\large\textcolor{aiured}{Applied Mathematics and Informatics Department}\par}",
        r"\vspace{2cm}", r"{\large " + DATE + r"\par}", r"\vspace*{1cm}", r"\end{titlepage}",
        r"\setcounter{page}{2}",
        r"\chapter*{Declaration of Authorship}", r"\addcontentsline{toc}{chapter}{Declaration of Authorship}",
        r"\noindent I, Iman \textsc{Mashrapov}, declare that this paper titled ``" + t + r"'' and the work presented in it are my own. I confirm that:",
        r"\begin{itemize}[itemsep=3pt]",
        r"\item This work was done wholly or mainly while in candidature for a degree at this University.",
        r"\item Where any part of this paper has previously been submitted for a degree or any other qualification at this University or any other institution, this has been clearly stated.",
        r"\item Where I have consulted the published work of others, this is always clearly attributed.",
        r"\item Where I have quoted from the work of others, the source is always given. With the exception of such quotations, this paper is entirely my own work.",
        r"\item I have acknowledged all main sources of help.",
        r"\item Where the paper is based on work done by myself jointly with others, I have made clear exactly what was done by others and what I have contributed myself.",
        r"\end{itemize}", r"\vspace{1.2cm}",
        r"\noindent Signed: \rule{9cm}{0.4pt}\\[1cm]", r"\noindent Date: \rule{9.4cm}{0.4pt}",
        r"\clearpage", r"\addcontentsline{toc}{chapter}{Abstract}",
        r"\begin{center}", r"{\textcolor{aiured}{\textsc{Ala-Too International University}}\par}", r"\vspace{0.2cm}",
        r"{\huge\emph{Abstract}\par}", r"\vspace{0.2cm}",
        r"{\textcolor{aiured}{Faculty of Engineering and Informatics}\\\textcolor{aiured}{Applied Mathematics and Informatics Department}\par}",
        r"\vspace{0.2cm}{\small BSc\par}\vspace{0.2cm}", r"{\bfseries " + t + r"\par}", r"\vspace{0.1cm}by Iman \textsc{Mashrapov}",
        r"\end{center}", r"\vspace{0.2cm}",
        r"\begin{spacing}{1.25}\noindent " + inline(fm.get("Abstract", "")) + r"\par", r"\vspace{0.3cm}",
        r"\noindent\textbf{Keywords:} " + inline(fm.get("Keywords", "")) + r"\par\end{spacing}", r"\vspace{0.4cm}",
        r"\noindent{\small\textbf{Authors and affiliations}\par}",
        r"\begin{spacing}{1.0}\small", "\n".join(r"\noindent " + a + r"\par" for a in aff), r"\end{spacing}",
        r"\clearpage",
        r"\begin{spacing}{1.0}", r"\tableofcontents", r"\end{spacing}",
        r"\vspace{0.6cm}", r"\section*{List of Abbreviations}", r"\addcontentsline{toc}{chapter}{List of Abbreviations}",
        r"\begingroup\small\renewcommand{\arraystretch}{1.1}",
        r"\noindent\begin{tabular}{@{}p{1.6cm}p{5.6cm}p{1.6cm}p{5.6cm}@{}}", "\n".join(pairs), r"\end{tabular}", r"\endgroup",
        r"\clearpage", r"\pagenumbering{arabic}", ""])


def build():
    md = (HERE / "paper_final.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    lines = md.split("\n")
    title = next(l[2:].strip() for l in lines if l.startswith("# "))
    start = next(i for i, l in enumerate(lines) if re.match(r"^# 1 ", l))
    fm, cur = {}, None
    for l in lines[:start]:
        if l.startswith("## "):
            cur = l[3:].strip(); fm[cur] = []; continue
        if cur:
            fm[cur].append(l)
    fm = {k: "\n".join(v).strip() for k, v in fm.items()}
    body_lines = lines[start:]
    ref_i = next(i for i, l in enumerate(body_lines) if l.strip() == "# References")
    main, refs = body_lines[:ref_i], body_lines[ref_i:]
    apx = (HERE / "appendix.md").read_text(encoding="utf-8").split("\n")
    OUTDIR.mkdir(exist_ok=True)
    tex = PREAMBLE + front(title, fm) + "\n".join(body(main)) + "\n" + "\n".join(body(apx, "appendix")) + "\n" + \
        "\n".join(body(refs)) + "\n\\end{document}\n"
    tex = tex.replace(r"\[REPOSITORY URL\]", r"\placeholder{REPOSITORY URL}").replace("[REPOSITORY URL]", r"\placeholder{REPOSITORY URL}")
    (OUTDIR / "Research_Paper_Final.tex").write_text(tex, encoding="utf-8")
    print("written", OUTDIR / "Research_Paper_Final.tex", len(tex), "chars")


if __name__ == "__main__":
    build()
