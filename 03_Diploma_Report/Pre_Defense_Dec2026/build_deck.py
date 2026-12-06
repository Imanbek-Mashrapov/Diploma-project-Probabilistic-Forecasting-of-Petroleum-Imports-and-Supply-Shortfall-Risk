# -*- coding: utf-8 -*-
"""Build Pre_Defense_Presentation_December_2026.pptx (16:9, editable, native charts).

Run:  python build_deck.py      (python-pptx >= 1.0)
Numbers are copied from petroleum-import-risk/reports (see EVIDENCE in build_docs.py).
"""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from lxml import etree

from script_content import SLIDES

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PIR = REPO / "04_Experiments_and_Data"
OUT = HERE / "Pre_Defense_Presentation_December_2026.pptx"

HEAD, BODY = "Cambria", "Calibri"
NAVY = RGBColor(0x1B, 0x2A, 0x41)
INK = RGBColor(0x2B, 0x33, 0x40)
MUTED = RGBColor(0x5F, 0x6B, 0x7D)
LINE = RGBColor(0xD3, 0xD9, 0xE1)
TINT = RGBColor(0xF1, 0xF4, 0xF8)
ACC = RGBColor(0xB8, 0x5A, 0x1B)       # burnt orange: the one accent
ACC_T = RGBColor(0xFB, 0xEC, 0xE1)
GREY_BAR = RGBColor(0xA9, 0xB3, 0xC1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
W = 13.333

# theme fonts -> Cambria / Calibri so new text boxes inherit them in PowerPoint
theme_part = [p for p in prs.part.package.iter_parts() if p.partname.endswith("theme1.xml")][0]
_root = etree.fromstring(theme_part.blob)
_ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
_root.find(".//a:majorFont/a:latin", _ns).set("typeface", HEAD)
_root.find(".//a:minorFont/a:latin", _ns).set("typeface", BODY)
theme_part._blob = etree.tostring(_root, xml_declaration=True, encoding="UTF-8", standalone=True)
prs.core_properties.author = "Imanbek Mashrapov"
prs.core_properties.title = "First pre-defence, December 2026"


# ---------------------------------------------------------------- helpers
def text(slide, x, y, w, h, paras, size=14, color=INK, bold=False, font=BODY, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, space=0, name=None, italic=False):
    """paras: str | list of paragraphs; a paragraph is str | list of (text, opts)."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    paras = paras if isinstance(paras, list) else [paras]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if space:
            p.space_after = Pt(space)
        segs = para if isinstance(para, list) else [(para, {})]
        for s, o in segs:
            r = p.add_run()
            r.text = s
            f = r.font
            f.name = o.get("font", font)
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.italic = o.get("italic", italic)
            f.color.rgb = o.get("color", color)
    return tb


def bullets(slide, x, y, w, h, items, size=14, color=INK, space=6, marker="•", mcolor=None):
    """Hanging-indent bullet list drawn with a real bullet character in pPr (no literal glyph in text)."""
    tb = text(slide, x, y, w, h, [it if isinstance(it, list) else [(it, {})] for it in items],
              size=size, color=color, space=space)
    for p in tb.text_frame.paragraphs:
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(int(Inches(0.22))))
        pPr.set("indent", str(-int(Inches(0.22))))
        bc = etree.SubElement(pPr, "{http://schemas.openxmlformats.org/drawingml/2006/main}buClr")
        clr = etree.SubElement(bc, "{http://schemas.openxmlformats.org/drawingml/2006/main}srgbClr")
        clr.set("val", str(mcolor or ACC))
        bu = etree.SubElement(pPr, "{http://schemas.openxmlformats.org/drawingml/2006/main}buChar")
        bu.set("char", marker)
    return tb


def box(slide, x, y, w, h, fill=TINT, line=None, shape=MSO_SHAPE.RECTANGLE, radius=None, lw=1.0):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(lw)
    s.shadow.inherit = False
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    s.text_frame.text = ""
    return s


def circle_num(slide, x, y, d, label, fill=NAVY, color=WHITE, size=13):
    c = box(slide, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = str(label)
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.name = BODY
    r.font.color.rgb = color
    return c


def arrow(slide, x1, y1, x2, y2, color=MUTED, width=1.5):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    tail = etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd")
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("h", "med")
    return c


def chip(slide, x, y, w, label, filled):
    s = box(slide, x, y, w, 0.3, fill=NAVY if filled else WHITE, line=None if filled else NAVY,
            shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    tf = s.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.name = BODY
    r.font.color.rgb = WHITE if filled else NAVY
    return s


def table(slide, x, y, w, col_w, rows, size=13, head_size=13, row_h=0.4, head_fill=NAVY, zebra=True,
          bold_first_col=False, valign_mid=True, head_h=None):
    nr, nc = len(rows), len(rows[0])
    gt = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr))
    tbl = gt.table
    # drop the built-in style banding so our fills are the only styling
    tblPr = tbl._tbl.tblPr
    tblPr.set("firstRow", "0")
    tblPr.set("bandRow", "0")
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i in range(nr):
        tbl.rows[i].height = Inches(head_h if (i == 0 and head_h) else row_h)
        for j in range(nc):
            cell = tbl.cell(i, j)
            val = rows[i][j]
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE if valign_mid else MSO_ANCHOR.TOP
            cell.fill.solid()
            if i == 0:
                cell.fill.fore_color.rgb = head_fill
            else:
                cell.fill.fore_color.rgb = TINT if (zebra and i % 2 == 0) else WHITE
            tf = cell.text_frame
            tf.word_wrap = True
            segs = val if isinstance(val, list) else [(str(val), {})]
            p = tf.paragraphs[0]
            for s, o in segs:
                r = p.add_run()
                r.text = s
                r.font.name = BODY
                r.font.size = Pt(head_size if i == 0 else o.get("size", size))
                r.font.bold = True if i == 0 else o.get("bold", bold_first_col and j == 0)
                r.font.italic = o.get("italic", False)
                r.font.color.rgb = WHITE if i == 0 else o.get("color", INK)
    return tbl


def frame(n, section, title, source=None):
    """Content slide: section tag, title, footer, slide number, source line."""
    s = prs.slides.add_slide(BLANK)
    text(s, 0.6, 0.32, 9.0, 0.3, section.upper(), size=11, color=ACC, bold=True)
    text(s, 0.6, 0.6, 12.1, 0.75, title, size=27, color=NAVY, bold=True, font=HEAD, anchor=MSO_ANCHOR.TOP)
    text(s, 0.6, 7.05, 8.0, 0.25, "I. Mashrapov · First pre-defence · FEI, Ala-Too International University · December 2026",
         size=10, color=MUTED)
    text(s, 11.9, 7.05, 0.83, 0.25, str(n), size=10, color=MUTED, align=PP_ALIGN.RIGHT)
    if source:
        text(s, 0.6, 6.68, 12.1, 0.3, [[("Source: ", {"bold": True}), (source, {})]], size=10, color=MUTED)
    return s


def notes(slide, n):
    spec = next((d for d in SLIDES if d["n"] == n), None)
    if spec is None:
        return
    body = spec["speech"]
    if spec["key"]:
        body += "\n\nKey message: " + spec["key"]
    if spec["transition"]:
        body += "\n\nTransition: " + spec["transition"]
    body += f"\n\nSuggested time: {spec['time']} s"
    slide.notes_slide.notes_text_frame.text = body


def picture(slide, path, x, y, w=None, h=None):
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y),
                                    Inches(w) if w else None, Inches(h) if h else None)


def style_chart(chart, size=12):
    chart.font.name = BODY
    chart.font.size = Pt(size)
    chart.font.color.rgb = INK


# ---------------------------------------------------------------- 1 Title
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, W, 7.5, fill=WHITE)
box(s, 0.6, 0.6, 12.13, 6.3, fill=TINT)
text(s, 1.1, 1.0, 11, 0.35, "DIPLOMA THESIS · SCIENTIFIC ARTICLE CATEGORY · FIRST PRE-DEFENCE", size=12, color=ACC, bold=True)
text(s, 1.1, 1.5, 11.1, 2.0,
     "Probabilistic Forecasting of Petroleum Imports and Supply-Shortfall Risk: "
     "Evidence from Kyrgyzstan and Other Landlocked Economies",
     size=34, color=NAVY, bold=True, font=HEAD)
text(s, 1.1, 3.95, 7.0, 1.6, [
    [("Imanbek Mashrapov", {"bold": True, "size": 20, "color": NAVY})],
    [("Supervisor: Dr. Remudin Reshid Mekuria", {"size": 16})],
    [("Faculty of Engineering and Informatics", {"size": 16})],
    [("Ala-Too International University, Bishkek", {"size": 16})],
], space=4)
text(s, 1.1, 5.85, 7.0, 0.5, "December 2026 · First pre-defence (Sections 1–3, target 40–50% completion)",
     size=14, color=MUTED)
# small motif: the three FEI sections covered today
for i, (lab, sub) in enumerate([("1", "Problems"), ("2", "Aim / Objectives"), ("3", "Methods & Material")]):
    yy = 3.95 + i * 0.62
    circle_num(s, 8.55, yy, 0.42, lab, fill=NAVY)
    text(s, 9.1, yy + 0.06, 3.3, 0.35, sub, size=15, color=NAVY, bold=True)
text(s, 8.55, 5.85, 3.9, 0.5, "Preliminary results (Section 4) are labelled as such.", size=12, color=MUTED, italic=True)
notes(s, 1)

# ---------------------------------------------------------------- 2 Background
s = frame(2, "Section 1 · Problems · Background and context",
          "Kyrgyzstan depends on fuel imports from one dominant supplier",
          "NSC Kyrgyz Republic, Fuel and Energy Balance 2024 (project table kyrgyz_import_dependency.csv); UN Comtrade snapshot "
          "2026-11-02, project calculations; Global Trade Alert (2023); Kun.uz (2026). Chart: reports/phase2/figures/fig01.")
stats = [
    ("77% / 86%", "Net import dependency of domestic gasoline / diesel use, 2024 (national energy balance)"),
    ("90%", "Russia's share of Kyrgyz gasoline import mass, Sep 2025 – Aug 2026 (released Comtrade data)"),
    ("0.89", "Median 12-month HHI of Kyrgyz gasoline suppliers (1.0 = a single supplier)"),
]
for i, (big, lab) in enumerate(stats):
    yy = 1.6 + i * 1.22
    text(s, 0.6, yy, 2.75, 0.7, big, size=30, color=ACC, bold=True, font=HEAD, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 3.45, yy + 0.02, 2.45, 1.05, lab, size=13, color=INK, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.6, 5.35, 5.2, 1.2, [
    [("Shocks: ", {"bold": True, "color": NAVY}),
     ("Russia banned gasoline and diesel exports in Sep 2023; Kyrgyzstan banned its own fuel exports in Jul 2026. "
      "Landlocked importers have few routes, few suppliers and few border crossings.", {})]], size=13)
pic = picture(s, PIR / "Figures/phase2/fig01_kyrgyz_monthly_imports.png", 6.15, 1.45, w=6.58)
text(s, 6.15, 1.45 + 6.58 * 900 / 1500 + 0.05, 6.58, 0.5,
     "Kyrgyzstan, monthly imports, thousand tonnes, Jan 2015 – Jun 2026. Grey: month missing or mass rejected "
     "(left blank, never zero-filled).", size=11, color=MUTED, italic=True)
notes(s, 2)

# ---------------------------------------------------------------- 3 Problem
s = frame(3, "Section 1 · Problems · Problem statement",
          "Planners see a fall in fuel imports only after it has happened",
          "thesis/section1_literature_review.md (1.1, 1.3, 1.10); reports/phase2/research_feasibility_report.md (publication lags).")
cards = [
    ("Practical problem", [
        "Customs data describe the past and appear 1 month to >2 years late, depending on the reporter",
        "No forward-looking, tested measure of fuel-import risk for a small landlocked importer",
    ]),
    ("Existing approaches and their limits", [
        "Fuel-demand forecasts: single country, often annual, point forecasts only",
        "Supply-security indices (HHI): describe the supplier mix; a ranking, not a probability; rarely tested",
        "Monitoring tools (IEA OMR, JODI): data or market balance, no country-level forecast",
    ]),
    ("Research gap", [
        "No calibrated, publication-lag-aware probabilistic forecast of monthly physical fuel imports for landlocked economies",
        "Forecast-based vs concentration-based screening tested only for Korea (Kwon & Jeong, 2026)",
    ]),
]
for i, (hd, items) in enumerate(cards):
    x = 0.6 + i * 4.1
    box(s, x, 1.55, 3.9, 3.55, fill=TINT)
    circle_num(s, x + 0.25, 1.75, 0.42, i + 1, fill=ACC if i == 2 else NAVY)
    text(s, x + 0.8, 1.78, 2.95, 0.45, hd, size=16, color=NAVY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    bullets(s, x + 0.25, 2.4, 3.45, 2.6, items, size=13.5, space=6)
box(s, 0.6, 5.3, 12.1, 1.2, fill=ACC_T)
text(s, 0.85, 5.4, 11.6, 1.0, [
    [("Definition used throughout. ", {"bold": True, "color": ACC}),
     ("The import-shortfall signal is the probability that recorded customs imports over the next three months fall "
      "below 75% of their seasonal baseline. It is ", {}), ("not", {"bold": True}),
     (" a confirmed physical fuel shortage: stocks, consumption, domestic refining and retail availability are not observed.", {})]],
     size=14, anchor=MSO_ANCHOR.MIDDLE)
notes(s, 3)

# ---------------------------------------------------------------- 4 Aim / objectives
s = frame(4, "Section 2 · Aim / Objectives",
          "Aim: forecast fuel imports with calibrated uncertainty",
          "Approved proposal (proposal/content.py); thesis/section2_aim_objectives.md 2.2, 2.4, 2.6. Status as of 2 Dec 2026.")
box(s, 0.6, 1.5, 12.1, 0.95, fill=TINT)
text(s, 0.85, 1.55, 11.6, 0.85, [
    [("Aim. ", {"bold": True, "color": NAVY}),
     ("Determine whether monthly physical imports of refined petroleum in landlocked economies, and the risk of an "
      "import-shortfall signal, can be forecast out of sample with calibrated uncertainty, using only information public "
      "on each forecast date (Kyrgyzstan as the detailed case).", {})]], size=14, anchor=MSO_ANCHOR.MIDDLE)
objs = [
    ("Build an audited, reproducible monthly import panel from UN Comtrade, validated against national data", "Largely met", True),
    ("Define a shortfall target that separates supply stress from weak demand", "Defined, not validated", False),
    ("Compare baseline, tree-based and global neural models under lag-aware rolling-origin evaluation", "Partly met", False),
    ("Measure the value of pooling, supplier structure and shock information (ablation)", "Partly met", False),
    ("Calibrate forecast distributions; evaluate warnings against concentration screening", "Partly met", False),
    ("Deliver a working prototype risk monitor", "Partly met (local)", False),
]
for i, (t, st, filled) in enumerate(objs):
    yy = 2.65 + i * 0.6
    circle_num(s, 0.6, yy + 0.02, 0.38, i + 1, fill=NAVY, size=12)
    text(s, 1.15, yy, 6.0, 0.5, t, size=13.5, anchor=MSO_ANCHOR.MIDDLE)
    chip(s, 7.3, yy + 0.08, 1.85, st, filled)
box(s, 9.5, 2.65, 3.2, 3.85, fill=WHITE, line=LINE)
text(s, 9.7, 2.75, 2.9, 0.35, "Scope and delimitations", size=14, color=NAVY, bold=True)
bullets(s, 9.7, 3.18, 2.85, 3.3, [
    "Gasoline proxy (HS 271011+12) and distillates (HS 271019+20); not \"diesel\"",
    "Monthly, Jan 2015 – Aug 2026",
    "Landlocked economies; no non-landlocked control group",
    "No stocks, consumption or retail data; no causal claims",
    "Kyrgyzstan as the detailed case; 12 other Tier 1 countries for comparison",
], size=12.5, space=5)
notes(s, 4)

# ---------------------------------------------------------------- 5 RQ / H
s = frame(5, "Section 2 · Research questions and hypotheses",
          "Four hypotheses, fixed before any model was trained",
          "Approved proposal, Section 1.3 (verbatim RQs and hypotheses); .claude/spec.md §2; tests in src/modeling/evaluate.py.")
rows = [
    ["", "Research question → hypothesis", "Variables and comparison", "Test", "Supported if"],
    [[("RQ1\nH1", {"bold": True})], "Does one model trained across countries beat local models for Kyrgyzstan?",
     "MASE at h = 3; global LightGBM vs best local model; Kyrgyz series", "HLN-corrected Diebold–Mariano, bootstrap CI",
     "MASE ≥ 5% lower, p < 0.05 (Holm)"],
    [[("RQ2\nH2", {"bold": True})], "Do global neural models beat gradient boosting, in normal and shock periods?",
     "MASE at h = 3; MLP/GRU vs LightGBM; normal vs documented shock windows", "HLN-corrected Diebold–Mariano",
     "Not better overall, better in shock windows"],
    [[("RQ3\nH3", {"bold": True})], "Do supplier structure and shock information add value beyond own history?",
     "Pinball loss; full vs own-history LightGBM; series with top supplier ≥ 70%", "HLN-corrected Diebold–Mariano, bootstrap CI",
     "Pinball loss ≥ 3% lower"],
    [[("RQ4\nH4", {"bold": True})], "Do calibrated forecasts warn of shortfalls better than concentration screening?",
     "Shortfall label (Q/B < 0.75); forecast probability vs HHI ranking", "Moving-block bootstrap (6-origin blocks)",
     "Higher PR-AUC and recall at a 10% alert budget"],
]
table(s, 0.6, 1.55, 12.1, [0.75, 3.55, 3.4, 2.3, 2.1], rows, size=13, row_h=0.88, head_h=0.5)
text(s, 0.6, 6.25, 12.1, 0.35, "All four tests at α = 0.05 with Holm correction. A null result is reported with the same prominence as a positive one.",
     size=13, color=NAVY, italic=True)
notes(s, 5)

# ---------------------------------------------------------------- 6 Literature
s = frame(6, "Section 1 · Literature review and research gap",
          "Methods exist, but are untested for landlocked fuel importers",
          "thesis/section1_literature_review.md (1.4–1.11); literature-review pipeline: 184 screened works, references verified via "
          "Crossref/DataCite. Full references: backup slide 16.")
rows = [
    ["Research direction", "Common approaches (examples)", "Limitations", "Contribution of this study"],
    [[("Petroleum import / demand forecasting", {"bold": True})], "ARIMA, ANN, SVR, ARDL (Zhu, 2023; Sharma et al., 2024; Sizza et al., 2025)",
     "Demand not imports; single country; annual; point forecasts", "Monthly physical imports, 22-series panel, quantiles"],
    [[("Probabilistic forecasting and calibration", {"bold": True})], "Proper scoring rules; conformalised quantile regression (Gneiting & Raftery, 2007; Romano et al., 2019)",
     "Rarely applied to petroleum trade; no coverage reported", "Conformal intervals; coverage and pinball loss reported"],
    [[("Global vs local models", {"bold": True})], "Cross-learning, boosting, RNNs (Montero-Manso & Hyndman, 2021; Hewamalage et al., 2022)",
     "Gain depends on series similarity; not tested on fuel imports", "H1/H2 test pooling and neural models"],
    [[("Supplier concentration, security indices", {"bold": True})], "HHI, vulnerability indices (Gupta, 2008; Le Coq & Paltseva, 2009)",
     "Descriptive; a ranking, not a probability; rarely tested", "H4: HHI as an explicit benchmark"],
    [[("Early warning, real-time data", {"bold": True})], "Dynamic trade-flow indicators; real-time datasets (Kwon & Jeong, 2026; Stark & Croushore, 2002)",
     "Maritime, non-fuel case; publication lags not modelled", "Release-date as-of replay of every input"],
]
table(s, 0.6, 1.5, 12.1, [2.6, 3.9, 2.9, 2.7], rows, size=12, head_size=13, row_h=0.88, head_h=0.5)
notes(s, 6)

# ---------------------------------------------------------------- 7 Data
s = frame(7, "Section 3 · Methods & Material · Data",
          "An audited, versioned panel: 22 evaluation series in 13 countries",
          "data/raw/un_comtrade/2026-11-02/manifest.jsonl; data/research/VERSION.json; reports/phase2/research_feasibility_report.md; "
          "reports/phase2/kyrgyz_validation.md; config/shock_events.csv.")
layers = [
    ("Raw", "878 UN Comtrade responses (snapshot 2026-11-02), stored unmodified with SHA-256 manifest; EIA, GPR, BIS, IMF, NSC files"),
    ("Processed", "Mass from net weight or kg only; partner rows summed; no interpolation, no zero-filling; unit-value checks"),
    ("Research v1.0.0", "Tier 1 (evaluation): 22 series, 13 countries, 3,021 obs.  Tiers 1+2 (training): 44 series, 22 countries, 5,549 obs."),
    ("Modelling", "As-of feature store: each value visible only after its first release date"),
]
for i, (hd, tx) in enumerate(layers):
    yy = 1.55 + i * 1.2
    box(s, 0.6, yy, 5.6, 0.95, fill=TINT if i != 2 else ACC_T)
    text(s, 0.8, yy + 0.08, 1.45, 0.8, hd, size=14, color=ACC if i == 2 else NAVY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 2.3, yy + 0.06, 3.75, 0.85, tx, size=12, anchor=MSO_ANCHOR.MIDDLE)
    if i < 3:
        arrow(s, 3.4, yy + 0.96, 3.4, yy + 1.19)
rows = [
    ["Item", "Description"],
    ["Countries", "43 landlocked candidates screened; Kyrgyzstan is the only Central Asian Tier 1 country (133 of 140 months observed)"],
    ["Targets", "Monthly import mass (t): gasoline proxy HS 271011+271012; distillates HS 271019+271020"],
    ["Period", "Jan 2015 – Aug 2026, monthly"],
    ["Explanatory", "Own lags and seasonality; HHI, top-supplier and Russia share; Brent, GPR, FX, CPI; 37-event shock calendar"],
    ["Validation", "KGZ gasoline vs energy balance: 3.7% mean abs. difference (6 full years, 2018, 2020–24); partner rows cover ≥ 90% of value in 99.4% of series-months"],
    ["Limitations", "HS6 mixes diesel, jet fuel, fuel oil; recent months are first releases; no Russian mirror data after 2021"],
]
table(s, 6.55, 1.55, 6.15, [1.35, 4.8], rows, size=11.5, head_size=12.5, row_h=0.66, bold_first_col=True)
notes(s, 7)

# ---------------------------------------------------------------- 8 Methodology
s = frame(8, "Section 3 · Methods & Material · Methodology",
          "Eleven steps from raw customs records to a tested shortfall signal",
          "docs/methodology.md; config/settings.yaml → modeling (rules v1.0); src/modeling/{features,baselines,learners,calibrate,evaluate}.py.")
steps = [
    ("Data acquisition", "Comtrade API, external sources"),
    ("Validation and QC", "Hashes, national cross-checks"),
    ("Preprocessing", "Mass rules, tiers, no imputation"),
    ("Exploratory analysis", "Seasonality, breaks, concentration"),
    ("As-of feature engineering", "Lagged to first release date"),
    ("Baseline models", "Naive, seasonal naive, mean, ETS, SARIMA"),
    ("Machine-learning models", "LightGBM local/global; MLP, GRU"),
    ("Probabilistic forecasting", "5 quantiles + conformal (CQR)"),
    ("Rolling-origin backtest", "43 monthly test origins"),
    ("Model evaluation", "MASE, pinball, coverage, HLN-DM"),
    ("Shortfall-signal assessment", "PR-AUC, recall@10%, Brier"),
]
for i, (hd, sub) in enumerate(steps):
    row, col = divmod(i, 6)
    x = 0.6 + col * 2.04
    yy = 1.55 + row * 1.85
    hl = i in (4, 7)
    box(s, x, yy, 1.86, 1.65, fill=ACC_T if hl else TINT)
    circle_num(s, x + 0.15, yy + 0.15, 0.4, i + 1, fill=ACC if hl else NAVY, size=12)
    text(s, x + 0.15, yy + 0.62, 1.62, 0.5, hd, size=12.5, color=NAVY, bold=True, anchor=MSO_ANCHOR.BOTTOM)
    text(s, x + 0.15, yy + 1.17, 1.62, 0.45, sub, size=11, color=MUTED)
box(s, 0.6 + 5 * 2.04, 1.55 + 1.85, 1.86, 1.65, fill=WHITE, line=LINE)
text(s, 0.6 + 5 * 2.04 + 0.15, 1.55 + 1.85 + 0.15, 1.6, 1.2,
     "Highlighted: the two design choices that make the evaluation realistic.", size=11, color=MUTED, italic=True)
text(s, 0.6, 5.3, 4.0, 0.35, "Why these methods", size=14, color=NAVY, bold=True)
bullets(s, 0.6, 5.7, 12.1, 0.95, [
    "Models enter in order of complexity, so each addition must beat a simpler one; trees are strong on short panels.",
    "Quantile outputs + conformal adjustment give honest intervals; the shortfall probability is read from them (no classifier on rare labels).",
], size=13, space=4)
notes(s, 8)

# ---------------------------------------------------------------- 9 Architecture
s = frame(9, "Section 3 · Methods & Material · Architecture and experimental design",
          "A layered research prototype with a strict rolling-origin design",
          "petroleum-import-risk/docs/system_architecture.md; reports/engineering/reproduction_check.md (2 Dec 2026); "
          "dashboard screenshot taken locally on 2 Dec 2026.")
arch = [
    ("Data sources", "Comtrade, EIA, GPR, BIS, IMF, NSC"),
    ("Ingestion + validation", "src/ingestion · verify_data"),
    ("Processing", "src/preprocessing"),
    ("Research dataset", "data/research v1.0.0"),
    ("As-of features", "features.py"),
    ("Models + conformal", "backtest.py · calibrate.py"),
    ("Risk signal + evaluation", "evaluate.py · H1–H4"),
]
bw, gap = 1.55, 0.2
for i, (hd, sub) in enumerate(arch):
    x = 0.6 + i * (bw + gap)
    box(s, x, 1.5, bw, 1.1, fill=ACC_T if i == 4 else TINT)
    text(s, x + 0.1, 1.56, bw - 0.2, 0.55, hd, size=12.5, color=NAVY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.08, 2.1, bw - 0.16, 0.45, sub, size=10.5, color=MUTED, align=PP_ALIGN.CENTER)
    if i < len(arch) - 1:
        arrow(s, x + bw + 0.02, 2.05, x + bw + gap - 0.02, 2.05)
text(s, 0.6, 2.72, 12.1, 0.3,
     "Outputs: stored forecasts → FastAPI service → Streamlit dashboard. Python 3.11, pandas, statsmodels, LightGBM, PyTorch (CPU).",
     size=12, color=INK)
# timeline
text(s, 0.6, 3.2, 7.2, 0.35, "Experimental design (expanding window, no random splits)", size=14, color=NAVY, bold=True)
x0, x1, yb = 0.75, 7.55, 3.85
yrs = list(range(2015, 2027))
def xm(y, m=1):
    return x0 + (x1 - x0) * ((y - 2015) + (m - 1) / 12) / 12.0
box(s, xm(2015), yb, xm(2021) - xm(2015), 0.36, fill=GREY_BAR)
text(s, xm(2015) + 0.08, yb, 2.6, 0.36, "History used for training", size=11, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
box(s, xm(2021), yb, xm(2023) - xm(2021), 0.36, fill=NAVY)
text(s, xm(2021) + 0.05, yb, 1.2, 0.36, "Calibration", size=11, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
box(s, xm(2023), yb, xm(2026, 8) - xm(2023), 0.36, fill=ACC)
text(s, xm(2023) + 0.08, yb, 2.3, 0.36, "Test: 43 origins", size=11, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
for y in yrs:
    if y % 2 == 1 or y == 2026:
        text(s, xm(y) - 0.3, yb + 0.42, 0.6, 0.25, str(y), size=10, color=MUTED, align=PP_ALIGN.CENTER)
bullets(s, 0.6, 4.65, 7.2, 1.9, [
    "Origins 2021-01 – 2022-12: conformal step and neural-model choice only; test 2023-01 – 2026-07",
    "Horizons h = 1, 3, 6 months and the next-3-month mean; global models refit every 3rd origin; neural nets: 5 seeds",
    "Reproducibility: pinned lock files, data checksums (verify_data), reproduce re-creates features and all evaluation tables bit-for-bit; 134 tests",
], size=12, space=4)
picture(s, HERE / "assets/dashboard_kgz_gasoline.png", 8.4, 3.15, w=4.3)
text(s, 8.4, 3.15 + 4.3 * 880 / 1300 + 0.05, 4.3, 0.5,
     "Initial prototype: Fuel Import Risk Monitor, Kyrgyzstan · gasoline (local run). Docker prepared, not yet verified.",
     size=10.5, color=MUTED, italic=True)
notes(s, 9)

# ---------------------------------------------------------------- 10 Results I
s = frame(10, "Preliminary results (v1.0 run, one data snapshot) · Forecast accuracy",
          "No model clearly beats simple benchmarks; H1–H3 not supported",
          "reports/phase3/results.md and tables/accuracy.csv (rules v1.0; 43 origins; 738 Tier 1 cases at h = 3 where every model forecast).")
models = [("Naive", 1.264), ("GRU, global", 1.092), ("MLP, global", 1.064), ("SARIMA", 1.059), ("Seasonal naive", 1.137),
          ("12-month mean", 0.989), ("ETS", 0.983), ("LightGBM, local", 0.982), ("LightGBM, global", 0.976)]
models.sort(key=lambda t: -t[1])
cd = CategoryChartData()
cd.categories = [m for m, _ in models]
cd.add_series("MASE, h = 3", [v for _, v in models])
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.6), Inches(1.5), Inches(6.2), Inches(5.0), cd)
ch = gf.chart
style_chart(ch, 12)
ch.has_title = True
ch.chart_title.text_frame.text = "MASE at h = 3 months (lower is better; 1 = seasonal-naive historical error)"
tr = ch.chart_title.text_frame.paragraphs[0].runs[0]
tr.font.size = Pt(13); tr.font.bold = True; tr.font.color.rgb = NAVY; tr.font.name = BODY
ch.has_legend = False
pl = ch.plots[0]
pl.gap_width = 55
pl.has_data_labels = True
dl = pl.data_labels
dl.number_format = "0.000"
dl.number_format_is_linked = False
dl.position = XL_LABEL_POSITION.OUTSIDE_END
dl.font.size = Pt(11)
dl.font.color.rgb = INK
ser = pl.series[0]
for i, (m, _) in enumerate(models):
    pt = ser.points[i]
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = ACC if m == "LightGBM, global" else GREY_BAR
va = ch.value_axis
va.minimum_scale, va.maximum_scale, va.major_unit = 0.8, 1.35, 0.1
va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = LINE
va.tick_labels.font.size = Pt(11)
va.tick_labels.font.color.rgb = MUTED
va.has_title = True
va.axis_title.text_frame.text = "MASE (unitless, scaled per series)"
va.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(11)
va.axis_title.text_frame.paragraphs[0].runs[0].font.color.rgb = MUTED
va.format.line.fill.background()
ca = ch.category_axis
ca.tick_labels.font.size = Pt(11.5)
ca.format.line.color.rgb = LINE
rows = [
    ["Hypothesis", "Effect (95% CI)", "p (Holm)", "Verdict"],
    ["H1  global vs local, KGZ", "−13.8% (−26.0 to +1.5)", "1.000", [("Not supported", {"bold": True})]],
    ["H2  neural vs LightGBM", "−12.0% overall; −12.1% in shocks", "1.000", [("Not supported", {"bold": True})]],
    ["H3  supplier + shock info", "+4.5% (−3.0 to +12.4)", "0.490", [("Not supported", {"bold": True})]],
]
table(s, 7.15, 1.55, 5.55, [1.85, 1.75, 0.75, 1.2], rows, size=12, head_size=12.5, row_h=0.62)
text(s, 7.15, 4.2, 5.55, 0.3, "Positive effect = first model better. Negative = worse.", size=11, color=MUTED, italic=True)
box(s, 7.15, 4.6, 5.55, 1.85, fill=TINT)
text(s, 7.35, 4.7, 5.2, 0.35, "Interval calibration works (LightGBM global, h = 3)", size=13.5, color=NAVY, bold=True)
text(s, 7.35, 5.12, 2.5, 0.6, "0.67 → 0.86", size=26, color=ACC, bold=True, font=HEAD)
text(s, 9.85, 5.15, 2.75, 0.6, "coverage of the 80% interval, raw → conformal", size=12)
text(s, 7.35, 5.78, 5.2, 0.6, "95% interval: 0.90 → 0.98. Best pinball loss: LightGBM global (0.244). Neural nets used fixed, untuned settings.",
     size=11.5, color=INK)
notes(s, 10)

# ---------------------------------------------------------------- 11 Results II
s = frame(11, "Preliminary results (v1.0 run, one data snapshot) · Import-shortfall signal",
          "H4 supported: the forecast ranks shortfalls better than HHI",
          "reports/phase3/results.md (H4, sensitivity, recalibration, exploratory R1); 861 Tier 1 next-3-month cases, 64 positives; "
          "Phase 2 event check: reports/phase2_5/statistical_review.md.")
cd = CategoryChartData()
cd.categories = ["Primary: Q/B < 0.75", "Q/B < 0.70", "Q/B < 0.80", "Event-based label"]
cd.add_series("Forecast probability (LightGBM)", (0.190, 0.148, 0.234, 0.387))
cd.add_series("HHI ranking", (0.065, 0.048, 0.089, 0.107))
cd.add_series("Base rate (no skill)", (0.074, 0.052, 0.110, 0.146))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.5), Inches(6.6), Inches(5.0), cd)
ch = gf.chart
style_chart(ch, 12)
ch.has_title = True
ch.chart_title.text_frame.text = "PR-AUC of shortfall warnings, next 3 months (higher is better)"
tr = ch.chart_title.text_frame.paragraphs[0].runs[0]
tr.font.size = Pt(13); tr.font.bold = True; tr.font.color.rgb = NAVY; tr.font.name = BODY
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.BOTTOM
ch.legend.include_in_layout = False
ch.legend.font.size = Pt(11)
pl = ch.plots[0]
pl.gap_width = 70
pl.overlap = -5
pl.has_data_labels = True
dl = pl.data_labels
dl.number_format = "0.00"
dl.number_format_is_linked = False
dl.position = XL_LABEL_POSITION.OUTSIDE_END
dl.font.size = Pt(10.5)
for ser, col in zip(pl.series, (ACC, NAVY, GREY_BAR)):
    ser.format.fill.solid()
    ser.format.fill.fore_color.rgb = col
va = ch.value_axis
va.minimum_scale, va.maximum_scale, va.major_unit = 0, 0.45, 0.1
va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = LINE
va.tick_labels.font.size = Pt(11)
va.tick_labels.font.color.rgb = MUTED
va.tick_labels.number_format = "0.0"
va.tick_labels.number_format_is_linked = False
va.has_title = True
va.axis_title.text_frame.text = "PR-AUC (0–1)"
va.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(11)
va.axis_title.text_frame.paragraphs[0].runs[0].font.color.rgb = MUTED
va.format.line.fill.background()
ch.category_axis.tick_labels.font.size = Pt(11)
ch.category_axis.format.line.color.rgb = LINE
callouts = [("0.19 vs 0.07", "PR-AUC, forecast vs HHI (base rate 0.074)"),
            ("30% vs 8%", "shortfalls caught with a 10% alert budget"),
            ("p < 0.001", "moving-block bootstrap, Holm-adjusted")]
for i, (big, lab) in enumerate(callouts):
    x = 7.55 + i * 1.75
    text(s, x, 1.55, 1.7, 0.55, big, size=20, color=ACC, bold=True, font=HEAD)
    text(s, x, 2.12, 1.6, 0.8, lab, size=11.5, color=INK)
box(s, 7.55, 3.15, 5.15, 3.35, fill=TINT)
text(s, 7.75, 3.25, 4.8, 0.35, "Limits of this result", size=14, color=NAVY, bold=True)
bullets(s, 7.75, 3.65, 4.8, 2.85, [
    "Not significantly better than simple forecasts (exploratory check, CIs include 0)",
    "861 overlapping cases contain only 28 episodes in 12 series",
    "Raw probabilities overstated (mean 0.171 vs 0.074); recalibrated: no Brier skill over base rate",
    "Volume labels matched 13 of 33 documented supply events (≈ chance)",
    "A ranking of import declines, not a probability of physical shortage",
], size=12.5, space=4)
notes(s, 11)

# ---------------------------------------------------------------- 12 Progress & limitations
s = frame(12, "Current progress and limitations",
          "Data, benchmark and prototype exist; validity checks remain",
          ".claude/spec.md §4 work plan; reports/phase3/results.md (Limits); reports/engineering/status_report.md; thesis/predefence_checklist.md.")
rows = [
    ["Component", "Status (2 Dec 2026)"],
    ["Data acquisition and validation (dataset v1.0.0)", [("Done", {"bold": True})]],
    ["Cleaning and tier rules v1.0", "Frozen; supervisor review pending"],
    ["As-of feature store", [("Done", {"bold": True})]],
    ["Model benchmark (9 models + 11 ablations)", "Done; RF, XGBoost, TCN, TFT not run"],
    ["Conformal calibration, H1–H4 evaluation", [("Done (v1.0 run)", {"bold": True})]],
    ["Risk Monitor (API + dashboard), 134 tests", "Works locally; Docker not verified"],
    ["Thesis Sections 1–3", "Drafts; being rewritten by the author"],
    ["Section 4–5, article", "Planned"],
]
table(s, 0.6, 1.5, 6.6, [3.75, 2.85], rows, size=12.5, head_size=13, row_h=0.55)
box(s, 7.55, 1.5, 5.15, 4.95, fill=WHITE, line=LINE)
text(s, 7.8, 1.62, 4.7, 0.35, "Known limitations and threats to validity", size=14, color=NAVY, bold=True)
bullets(s, 7.8, 2.05, 4.7, 4.3, [
    "Pseudo-real-time: one snapshot with latest values; release timing replayed, revisions not",
    "Recent Kyrgyz data are first releases; national figures later ~9% higher (all goods)",
    "Shortfall labels are a weak proxy for supply stress",
    "Tiers chosen on the full window, which includes the test block",
    "Hyperparameters fixed, not tuned; small neural arm",
    "Planned robustness checks (COVID, 2015–17, breaks, SHAP, lead time) not yet run",
    "Importer types (strict importer vs producer) hand-assigned, not yet sourced",
    "Kyrgyz gasoline HHI is almost constant (~0.9), so concentration has little variation to test",
], size=13, space=6)
notes(s, 12)

# ---------------------------------------------------------------- 13 Next steps
s = frame(13, "Next steps and conclusion",
          "Roadmap to the final defence",
          "FEI Diploma Guideline (27 Oct 2026), §4 timeline; .claude/spec.md §4–6; thesis/predefence_checklist.md §6.")
mil = [
    ("Dec 2026", "1st pre-defence", ["Rewrite Sections 1–3", "Supervisor review of rules v1.0"]),
    ("Jan – Mar 2027", "Validation work", ["Third Comtrade snapshot (revisions)", "Tier re-screen on data to 2022",
                                            "Robustness: COVID, 2015–17, breaks, SHAP, lead time"]),
    ("Apr 2027", "2nd pre-defence (80–90%)", ["Section 4 outcomes", "Docker + clean Linux install verified",
                                              "Article draft; arXiv preprint route"]),
    ("May – Jun 2027", "Report and defence", ["Final report 10–15 May", "Defence 1–5 June"]),
]
yl = 1.95
s.shapes  # noqa
ln = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(0.8), Inches(yl), Inches(12.5), Inches(yl))
ln.line.color.rgb = LINE
ln.line.width = Pt(2)
for i, (when, what, tasks) in enumerate(mil):
    x = 0.6 + i * 3.05
    circle_num(s, x + 0.2, yl - 0.2, 0.4, i + 1, fill=ACC if i == 0 else NAVY, size=12)
    text(s, x, yl + 0.35, 2.85, 0.35, when, size=15, color=ACC if i == 0 else NAVY, bold=True)
    text(s, x, yl + 0.72, 2.85, 0.35, what, size=13, color=MUTED)
    bullets(s, x, yl + 1.15, 2.8, 1.7, tasks, size=12.5, space=4)
box(s, 0.6, 4.75, 12.1, 1.5, fill=ACC_T)
text(s, 0.85, 4.85, 11.6, 1.3, [
    [("Principal contribution. ", {"bold": True, "color": ACC}),
     ("To the best of the searches run (to Nov 2026), the first tested, calibrated and publication-lag-aware benchmark of "
      "import-shortfall signals for landlocked fuel importers: an audited open panel, a reproducible as-of evaluation, and "
      "results reported whether positive (H4) or negative (H1–H3).", {})]], size=14.5, anchor=MSO_ANCHOR.MIDDLE)
notes(s, 13)

# ---------------------------------------------------------------- 14 Thank you
s = prs.slides.add_slide(BLANK)
box(s, 0.6, 0.6, 12.13, 6.3, fill=TINT)
text(s, 1.1, 2.0, 11.1, 1.0, "Thank you", size=44, color=NAVY, bold=True, font=HEAD)
text(s, 1.1, 3.05, 11.1, 0.6, "Questions and discussion", size=24, color=ACC)
text(s, 1.1, 4.3, 11.1, 1.2, [
    "Imanbek Mashrapov · Supervisor: Dr. Remudin Reshid Mekuria",
    "Faculty of Engineering and Informatics, Ala-Too International University",
], size=15, color=INK, space=4)
text(s, 1.1, 5.7, 11.1, 0.6, "Backup slides: Kyrgyz forecast fan charts (15) · References and AI-use disclosure (16) · Resources and infrastructure (17)",
     size=12, color=MUTED, italic=True)
text(s, 11.9, 7.05, 0.83, 0.25, "14", size=10, color=MUTED, align=PP_ALIGN.RIGHT)
notes(s, 14)

# ---------------------------------------------------------------- 15 Backup: KGZ fans
s = frame(15, "Backup · Preliminary results",
          "Kyrgyzstan: 3-month-ahead forecasts with 80% and 95% intervals",
          "reports/phase3/figures/fig04_kgz_forecasts.png (conformal LightGBM global, origins 2023-01 to 2026-07; thousand tonnes).")
picture(s, PIR / "Figures/phase3/fig04_kgz_forecasts.png", 1.6, 1.45, h=5.1)
s.notes_slide.notes_text_frame.text = (
    "Backup. Use if asked how the forecasts look for Kyrgyzstan. Black points: actual imports; blue line: median "
    "forecast three months ahead; bands: 80% and 95% conformal intervals. Gaps are months without a usable record.")

# ---------------------------------------------------------------- 16 Backup: references
s = frame(16, "Backup · References and AI-use disclosure", "References cited on the slides")
refs = [
    "Diebold, F. X., & Mariano, R. S. (1995). Comparing predictive accuracy. J. Bus. Econ. Stat., 13(3), 253–263.",
    "Global Trade Alert. (2023). Russia: Restriction on the export of motor gasoline and diesel fuel.",
    "Gneiting, T., & Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. JASA, 102(477), 359–378.",
    "Gupta, E. (2008). Oil vulnerability index of oil-importing countries. Energy Policy, 36(3), 1195–1211.",
    "Harvey, D., Leybourne, S., & Newbold, P. (1997). Testing the equality of prediction mean squared errors. IJF, 13(2), 281–291.",
    "Hewamalage, H., Bergmeir, C., & Bandara, K. (2022). Global models for time series forecasting. Pattern Recognition, 124, 108441.",
    "Holm, S. (1979). A simple sequentially rejective multiple test procedure. Scand. J. Stat., 6(2), 65–70.",
    "Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. IJF, 22(4), 679–688.",
    "Ke, G., et al. (2017). LightGBM: A highly efficient gradient boosting decision tree. NeurIPS 30.",
    "Kun.uz. (2026, July 15). Kyrgyzstan imposes indefinite ban on fuel exports to prevent shortages.",
    "Kwon, M., & Jeong, D. (2026). Dynamic trade flow indicators outperform import concentration in supply disruption early warning. Front. Mar. Sci., 13, 1956773.",
    "Le Coq, C., & Paltseva, E. (2009). Measuring the security of external energy supply in the EU. Energy Policy, 37(11), 4474–4481.",
    "Montero-Manso, P., & Hyndman, R. J. (2021). Principles and algorithms for forecasting groups of time series. IJF, 37(4), 1632–1653.",
    "National Statistical Committee of the Kyrgyz Republic. Fuel and energy balance (2024 edition).",
    "Romano, Y., Patterson, E., & Candès, E. J. (2019). Conformalized quantile regression. arXiv:1905.03222.",
    "Saito, T., & Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot. PLoS ONE, 10(3), e0118432.",
    "Sharma, A. M., Baby, S., & Raghu, V. (2024). Forecasting high speed diesel demand in India. IJEEP, 14(1), 496–506.",
    "Sizza, H., Nyangarika, A., & Kivevele, T. (2025). Determinants of petroleum product import demand in Tanzania. Qual. Quant., 60(1), 995–1021.",
    "Stark, T., & Croushore, D. (2002). Forecasting with a real-time data set for macroeconomists. J. Macroecon., 24(4), 507–531.",
    "United Nations Statistics Division. (2026). UN Comtrade database. https://comtrade.un.org/",
    "Zhu, H. (2023). Oil demand forecasting in importing and exporting countries. Sustainability, 15(18), 13592.",
]
half = (len(refs) + 1) // 2
for c, chunk in enumerate((refs[:half], refs[half:])):
    text(s, 0.6 + c * 6.15, 1.45, 5.95, 4.6, chunk, size=10.5, color=INK, space=3.5)
box(s, 0.6, 6.0, 12.1, 0.62, fill=TINT)
text(s, 0.8, 6.04, 11.7, 0.55,
     [[("AI-use disclosure. ", {"bold": True, "color": NAVY}),
       ("An AI assistant (Claude, Anthropic) was used for code review, engineering support and drafting of text and slides. "
        "All numbers were checked against the project's output files; the author reviews, rewrites and defends all content.", {})]],
     size=11, anchor=MSO_ANCHOR.MIDDLE)
s.notes_slide.notes_text_frame.text = "Backup. References in APA style; full list in thesis Section 1. Holm (1979) and Ke et al. (2017) not yet checked against Crossref."

# ---------------------------------------------------------------- 17 Backup: resources
s = frame(17, "Backup · Section 3 · Resources and infrastructure",
          "The research runs on free data and open-source software",
          "petroleum-import-risk/README.md; config/settings.yaml (Comtrade limits checked 2026-11-02); requirements*.lock; "
          "docs/reproducibility.md; thesis/section3_methods_material.md 3.8-3.10.")
rows = [
    ["Resource", "Facts (verified)", "Still to be supplied by the author"],
    ["Hardware", "Windows 11 workstation, 12 CPU cores; CPU build of PyTorch, no GPU needed", "CPU model, RAM, disk"],
    ["Software", "Python 3.11.5; pandas, statsmodels, LightGBM 4.7, PyTorch 2.15 (CPU), FastAPI, Streamlit; pinned lock files with SHA-256 hashes", "-"],
    ["Data access", "UN Comtrade free key: 500 calls/day; the panel pull needs ~324 calls (0.65 of one day's quota); EIA, GPR, BIS, IMF, NSC public", "-"],
    ["Compute time", "Full backtest 15-30 min on 12 cores; reproduction check 4-7 min", "Own timing of the full backtest"],
    ["Costs (funds)", "Data and software: free", "Workstation, electricity, hosting, AI-tool subscription; person-hours per work package"],
]
table(s, 0.6, 1.55, 12.1, [1.8, 6.5, 3.8], rows, size=13, head_size=13, row_h=0.8, head_h=0.5, bold_first_col=True)
s.notes_slide.notes_text_frame.text = ("Backup for questions on infrastructure and budget (FEI Section 3: facilities, MVP, funds). "
    "Fill the right-hand column before the pre-defence.")

prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
