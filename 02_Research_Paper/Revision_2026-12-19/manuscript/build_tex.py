"""Write a LaTeX version of the revised paper from the same content as build.py (the supplement exists as DOCX and PDF only).

usage: "C:/Program Files/Python311/python.exe" build_tex.py
Outputs, one folder up: revised_manuscript.tex, revised_manuscript_Overleaf.zip (figures as vector PDF)
Compile: pdfLaTeX (Overleaf default). The reference list is embedded (thebibliography, IEEE style, built from refs.bib
by build.py's formatter), so no BibTeX run is needed; figures come from figures/.
"""
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import content_main as CM  # noqa: E402

# Equations: identical in meaning to the MathML in content_main.py and to Archive/2026-12-13_draft_IEEE/main.tex
EQ_TEX = {
    "eq:target": r"z_{i,\tau,h} = \log\left(1 + y_{i,\tau+h}\right) - \ell_{i,\tau}",
    "eq:back": r"f_{q} = \exp\left(z_{q} + \ell_{i,\tau}\right) - 1",
    "eq:pinball": r"L_{q}\left(y, f_{q}\right) = \max\left\{ q\,(y - f_{q}),\; (q - 1)\,(y - f_{q}) \right\}",
    "eq:score": r"s = \max\left\{ z_{\mathrm{lo}} - z,\; z - z_{\mathrm{hi}} \right\}",
    "eq:signal": r"S_{i,t} = \mathbf{1}\left[ Q_{i,t} / B_{i,t} < 0.75 \right]",
    "eq:prob": r"p_{i,\tau} = F_{i,\tau}\left( \log\left(1 + 0.75\, B^{*}_{i,\tau}\right) - \ell_{i,\tau} \right)",
    "eq:mase": r"\mathrm{MASE} = \frac{1}{n} \sum_{c=1}^{n} \frac{\left| y_{c} - f_{c}(0.5) \right|}{d_{c}}",
    "eq:meanpin": r"\mathrm{PL} = \frac{1}{5} \sum_{q} \frac{L_{q}\left(y, f_{q}\right)}{d_{i,\tau}}",
}
UNI = {"τ": r"$\tau$", "ℓ": r"$\ell$", "ℱ": r"$\mathcal{F}$", "−": r"$-$", "–": "--", "—": "---", "×": r"$\times$",
       "≥": r"$\geq$", "ë": r"\"{e}", "é": r"\'{e}", "è": r"\`{e}", "ć": r"\'{c}", "“": "``", "”": "''", "‘": "`", "’": "'", "…": r"\ldots{}", "\u2002": " "}
TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|_\{.+?\}|\^\{.+?\}|\[@[^\]]+\]|\{(?:tab|fig|eq|sec):[^}]+\}|\[PLACEHOLDER:[^\]]+\])")
REFNAME = {"tab": "Table~", "fig": "Fig.~", "sec": "Section~"}


def esc(s):
    s = s.replace("\\", r"\textbackslash{}")
    for a, b in (("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("$", r"\$"), ("<", r"$<$"), (">", r"$>$")):
        s = s.replace(a, b)
    s = s.replace("~", r"\textasciitilde{}")
    for a, b in UNI.items():
        s = s.replace(a, b)
    return s.replace("$$", "")


def tex(text):
    out = []
    for tok in TOKEN.split(text):
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            out.append(r"\textbf{" + tex(tok[2:-2]) + "}")
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            out.append(r"\emph{" + tex(tok[1:-1]) + "}")
        elif tok.startswith("_{"):
            out.append(r"\textsubscript{" + esc(tok[2:-1]) + "}")
        elif tok.startswith("^{"):
            out.append(r"\textsuperscript{" + esc(tok[2:-1]) + "}")
        elif tok.startswith("[@"):
            out.append(r"\cite{" + ",".join(k.strip() for k in tok[2:-1].split(",")) + "}")
        elif re.fullmatch(r"\{(tab|fig|eq|sec):[^}]+\}", tok):
            lab = tok[1:-1]
            kind = lab.split(":")[0]
            out.append(r"(\ref{" + lab + "})" if kind == "eq" else REFNAME[kind] + r"\ref{" + lab + "}")
        elif tok.startswith("[PLACEHOLDER"):
            out.append(r"\placeholder{" + esc(tok[14:-1]) + "}")
        else:
            out.append(esc(tok))
    return "".join(out)


def table(spec, wide_note=True):
    lines = [r"\begin{table}[!htbp]", r"\centering", r"\caption{" + tex(spec["title"]) + "}", r"\label{" + spec["id"] + "}",
             r"\footnotesize"]
    for pi, panel in enumerate(spec.get("panels", [spec])):
        if "panels" in spec:
            lines.append((r"\vspace{4pt}" if pi else "") + r"\par\noindent\emph{" + tex(panel["title"]) + r"}\par\vspace{2pt}")
        widths = panel["widths"]
        align = panel.get("align", "l" * len(widths))
        total = sum(widths)
        cols = []
        for w, a in zip(widths, align):
            frac = w / total
            just = {"l": r"\raggedright", "c": r"\centering", "r": r"\raggedleft"}[a]
            cols.append(r">{" + just + r"\arraybackslash}p{\dimexpr " + f"{frac:.3f}" + r"\linewidth-2\tabcolsep\relax}")
        lines.append(r"\begin{tabular}{@{}" + "".join(cols) + "@{}}")
        lines.append(r"\toprule")
        lines.append(" & ".join(r"\textbf{" + tex(h) + "}" for h in panel["header"]) + r" \\")
        lines.append(r"\midrule")
        for r in panel["rows"]:
            lines.append(" & ".join(tex(c) for c in r) + r" \\")
        lines.append(r"\bottomrule")
        lines.append(r"\end{tabular}")
    if spec.get("note"):
        lines.append(r"\par\vspace{2pt}{\scriptsize " + tex(spec["note"]) + r"\par}")
    lines.append(r"\end{table}")
    return "\n".join(lines)


def body(blocks, numbered="roman"):
    out = []
    for b in blocks:
        k = b[0]
        if k == "h1":
            out.append(r"\section{" + tex(b[1]) + "}" + (r"\label{" + b[2] + "}" if b[2] else ""))
        elif k == "h1n":
            out.append(r"\section*{" + tex(b[1]) + "}")
        elif k == "h2":
            out.append(r"\subsection{" + tex(b[1]) + "}")
        elif k == "p":
            out.append((r"\noindent " if len(b) > 2 and b[2] == "noindent" else "") + tex(b[1]))
        elif k == "list":
            out.append(r"\begin{itemize}[leftmargin=1.2em,itemsep=2pt,topsep=3pt]")
            out += [r"\item " + tex(x) for x in b[1]]
            out.append(r"\end{itemize}")
        elif k == "eq":
            out.append(r"\begin{equation}" + "\n" + EQ_TEX[b[2]] + "\n" + r"\label{" + b[2] + "}\n" + r"\end{equation}")
        elif k == "fig":
            out.append("\n".join([r"\begin{figure}[!htbp]", r"\centering",
                                  r"\includegraphics[width=" + f"{b[2]:.1f}" + "cm]{" + b[1].replace(".png", ".pdf") + "}",
                                  r"\caption{" + tex(b[3]) + "}", r"\label{" + (b[4] if ":" in b[4] else "fig:" + b[4]) + "}", r"\end{figure}"]))
        elif k == "table":
            out.append(table(b[1]))
    return "\n\n".join(out)


PREAMBLE = r"""\documentclass[11pt,a4paper]{article}
\usepackage[a4paper,margin=2cm,footskip=1cm]{geometry}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{amsmath}
\usepackage{newtxtext,newtxmath}
\usepackage{graphicx}
\usepackage{booktabs,array}
\usepackage{enumitem}
\usepackage{xcolor}
\usepackage[font=small,labelfont=bf,labelsep=period]{caption}
\usepackage{titlesec}
\usepackage[hidelinks]{hyperref}
\usepackage{url}
\usepackage{cite}
\graphicspath{{figures/}}
\setlength{\parindent}{0.5cm}
\setlength{\parskip}{2pt}
\linespread{1.0}
\newcommand{\placeholder}[1]{\textcolor{red}{[#1]}}
\titleformat{\section}{\centering\normalsize\bfseries\scshape}{\thesection.}{0.5em}{}
\titleformat{\subsection}{\normalsize\itshape}{\thesubsection.}{0.5em}{}
\titleformat{name=\section,numberless}{\centering\normalsize\bfseries\scshape}{}{0pt}{}
\titlespacing*{\section}{0pt}{10pt}{5pt}
\titlespacing*{\subsection}{0pt}{6pt}{3pt}
\captionsetup[table]{position=top,skip=3pt,font=footnotesize,labelsep=newline,justification=centering}
\captionsetup[figure]{font=footnotesize,justification=justified,singlelinecheck=false}
"""


def main_tex(CM=CM):
    au = []
    for name, aff, extra in CM.AUTHORS:
        n = tex(name) if not name.startswith("[PLACEHOLDER") else r"\placeholder{" + esc(name[14:-1]) + "}"
        au.append(r"{\bfseries " + n + r"}\\ {\small\itshape " + tex(aff) + "}" + (r"\\ {\small " + tex(extra) + "}" if extra else ""))
    s = [PREAMBLE,
         r"\renewcommand{\thesection}{\Roman{section}}",
         r"\renewcommand{\thesubsection}{\Alph{subsection}}",
         r"\renewcommand{\thetable}{\Roman{table}}",
         r"\captionsetup[table]{name=TABLE,labelfont={sc},textfont={}}",
         r"\begin{document}",
         r"\begin{center}",
         r"{\LARGE\bfseries " + tex(CM.TITLE) + r"\par}\vspace{10pt}",
         (r"\\[8pt]" + "\n").join(au),
         r"\end{center}",
         r"\vspace{4pt}",
         r"\begin{quote}\small\noindent\textbf{\emph{Abstract}}---" + tex(CM.ABSTRACT),
         r"\par\vspace{4pt}\noindent\textbf{\emph{Index Terms}}---" + tex(CM.KEYWORDS) + r".\end{quote}",
         body(CM.BLOCKS),
         bibliography(CM),
         r"\end{document}", ""]
    return "\n\n".join(s)


def bib_item(text):
    """IEEE reference string from build.ieee (with *italic* markup) -> LaTeX, DOIs and URLs as links."""
    m = re.search(r", doi: (\S+)\.$", text)
    if m:
        doi = m.group(1)
        return tex(text[:m.start()]) + r", doi: \href{https://doi.org/" + doi + r"}{\nolinkurl{" + doi + "}}."
    m = re.search(r" \[Online\]\. Available: (\S+)$", text)
    if m:
        return tex(text[:m.start()]) + r" [Online]. Available: \url{" + m.group(1) + "}"
    return tex(text)


def bibliography(CM):
    """Embedded reference list (no BibTeX needed), numbered in order of first citation, as in the DOCX/PDF."""
    import build  # same parser, IEEE formatter and citation order as the DOCX build
    refs = build.Refs(CM.BLOCKS)
    bib = build.parse_bib(HERE / "refs.bib")
    missing = [k for k in refs.cites if k not in bib]
    if missing:
        sys.exit(f"citations without a bib entry: {missing}")
    items = [r"\bibitem{" + key + "} " + bib_item(build.ieee(key, *bib[key]))
             for key, _ in sorted(refs.cites.items(), key=lambda kv: kv[1])]
    return "\n".join([r"\begin{thebibliography}{" + str(len(items)) + "}", r"\footnotesize", r"\setlength{\itemsep}{1pt}"]
                     + items + [r"\end{thebibliography}"])


if __name__ == "__main__":
    OUT = HERE.parent
    text = main_tex(CM)
    (OUT / "revised_manuscript.tex").write_text(text, encoding="utf-8", newline="\n")
    figs = sorted(set(re.findall(r"\\includegraphics\[[^]]*\]\{([^}]+)\}", text)))
    with zipfile.ZipFile(OUT / "revised_manuscript_Overleaf.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("revised_manuscript.tex", text)
        for g in figs:
            z.write(HERE / "figures" / g, f"figures/{g}")
    print("written: revised_manuscript.tex and the Overleaf zip with figures", figs)
