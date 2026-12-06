# -*- coding: utf-8 -*-
"""Build the three Word deliverables for the first pre-defence (December 2026):

  Pre_Defense_Speaker_Script.docx
  Committee_QA_Preparation.docx
  Pre_Defense_Compliance_Checklist.docx

Run:  python build_docs.py      (python-docx >= 1.1)
All numbers come from project files listed in EVIDENCE. AI-assisted draft: the author must review and rewrite.
"""
from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

from script_content import SLIDES, TOTAL_SECONDS

HERE = Path(__file__).resolve().parent
NAVY = RGBColor(0x1B, 0x2A, 0x41)
ACC = RGBColor(0xB8, 0x5A, 0x1B)
MUTED = RGBColor(0x5F, 0x6B, 0x7D)
TITLE = ("Probabilistic Forecasting of Petroleum Imports and Supply-Shortfall Risk: "
         "Evidence from Kyrgyzstan and Other Landlocked Economies")
BANNER = ("AI-assisted draft prepared from the project files. The author must check every statement, rewrite the "
          "text in their own words and be able to explain it (FEI guideline: plagiarism + AI-generated content ≤ 30%).")


# ---------------------------------------------------------------- helpers
def new_doc(title, subtitle):
    d = Document()
    sec = d.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    for side in ("left_margin", "right_margin"):
        setattr(sec, side, Cm(2.2))
    sec.top_margin = sec.bottom_margin = Cm(2.0)
    st = d.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(11)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.line_spacing = 1.1
    for lvl, size in ((1, 15), (2, 12.5), (3, 11.5)):
        h = d.styles[f"Heading {lvl}"]
        h.font.name = "Cambria"
        rf = h.element.rPr.rFonts
        for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(k), "Cambria")
        for k in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if rf.get(qn(k)) is not None:
                del rf.attrib[qn(k)]
        h.font.size = Pt(size)
        h.font.bold = True
        h.font.color.rgb = NAVY
        h.paragraph_format.space_before = Pt(14 if lvl == 1 else 10)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
    d.core_properties.author = "Imanbek Mashrapov"
    d.core_properties.title = title
    p = d.add_paragraph()
    r = p.add_run(title)
    r.font.name = "Cambria"; r.font.size = Pt(20); r.bold = True; r.font.color.rgb = NAVY
    p = d.add_paragraph()
    r = p.add_run(subtitle)
    r.font.size = Pt(11.5); r.font.color.rgb = MUTED
    note(d, BANNER)
    # footer with page numbers
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = fp.add_run("I. Mashrapov · First pre-defence, December 2026 · page ")
    run.font.size = Pt(9); run.font.color.rgb = MUTED
    _field(fp, "PAGE")
    return d


def _field(par, code):
    r = par.add_run()
    r.font.size = Pt(9)
    for tag, txt in (("begin", None), (None, code), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar"); el.set(qn("w:fldCharType"), tag); r._r.append(el)
        else:
            el = OxmlElement("w:instrText"); el.set(qn("xml:space"), "preserve"); el.text = txt; r._r.append(el)


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_fill)
    tcPr.append(sh)


def note(d, text, fill="FBECE1"):
    t = d.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0, 0)
    shade(c, fill)
    c.paragraphs[0].add_run(text).font.size = Pt(10)
    d.add_paragraph()


def para(d, parts, size=None, style=None, after=None):
    p = d.add_paragraph(style=style)
    for part in parts if isinstance(parts, list) else [parts]:
        txt, kw = (part, {}) if isinstance(part, str) else part
        r = p.add_run(txt)
        r.bold = kw.get("b", False); r.italic = kw.get("i", False)
        if kw.get("c"):
            r.font.color.rgb = kw["c"]
        if size:
            r.font.size = Pt(size)
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    return p


def bullet(d, parts):
    return para(d, parts, style="List Bullet", after=3)


def table(d, rows, widths_cm, size=9.5, head_fill="1B2A41"):
    t = d.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.width = Cm(widths_cm[j])
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.size = Pt(size)
            if i == 0:
                r.bold = True; r.font.color.rgb = RGBColor(255, 255, 255)
                shade(c, head_fill)
            elif i % 2 == 0:
                shade(c, "F1F4F8")
    # repeat header row on page breaks
    trPr = t.rows[0]._tr.get_or_add_trPr()
    h = OxmlElement("w:tblHeader"); h.set(qn("w:val"), "true"); trPr.append(h)
    d.add_paragraph()
    return t


def mmss(sec):
    return f"{sec // 60}:{sec % 60:02d}"


# ================================================================ 1. Speaker script
d = new_doc("Pre-Defence Speaker Script",
            f"{TITLE}\nImanbek Mashrapov · Supervisor: Dr. Remudin Reshid Mekuria · FEI, Ala-Too International University · "
            f"First pre-defence, December 2026 · Deck: Pre_Defense_Presentation_December_2026.pptx")
d.add_heading("How to use this script", level=1)
bullet(d, [f"Target length: about {TOTAL_SECONDS // 60} minutes for slides 1–14 "
           f"(sum of slide timings {mmss(TOTAL_SECONDS)}). Slides 15–17 are backup slides for questions only."])
bullet(d, ["The guideline does not fix a duration. If the committee or supervisor gives 7 minutes, shorten slides 6, 8 and 12 first "
           "(read only their key message)."])
bullet(d, ["Speak from the key messages, not from the full text. The full text is for rehearsal. The same text is in the slide notes."])
bullet(d, ["Technical terms are explained the first time they appear: HHI (slide 2), as-of (slide 8), MASE (slide 10), PR-AUC (slide 11)."])
bullet(d, ["Numbers on slides 10–11 are preliminary (v1.0 run, one data snapshot). Say \"preliminary\" when you show them."])

d.add_heading("Timing overview", level=1)
rows = [["Slide", "Title", "Time", "Cumulative"]]
cum = 0
for sl in SLIDES:
    cum += sl["time"]
    rows.append([str(sl["n"]), sl["title"], mmss(sl["time"]), mmss(cum)])
table(d, rows, [1.4, 9.6, 2.0, 2.6], size=10)

for sl in SLIDES:
    d.add_heading(f"Slide {sl['n']} — {sl['title']}", level=2)
    para(d, [("Suggested speaking time: ", {"b": True}), f"{sl['time']} seconds"], after=4)
    para(d, [("Full speech", {"b": True, "c": NAVY})], after=2)
    para(d, sl["speech"])
    if sl["key"]:
        para(d, [("Key message: ", {"b": True, "c": ACC}), sl["key"]], after=3)
    if sl["question"]:
        para(d, [("Possible follow-up question: ", {"b": True}), sl["question"],
                 ("  (answer: see Committee_QA_Preparation.docx)", {"i": True, "c": MUTED})], after=3)
    if sl["transition"]:
        para(d, [("Transition: ", {"b": True}), ("“" + sl["transition"] + "”", {"i": True})], after=8)

d.add_heading("Terms to explain if asked", level=1)
terms = [
    ("HHI (Herfindahl–Hirschman index)", "Sum of squared supplier shares of import mass over the last 12 months. 1.0 = one supplier."),
    ("As-of / release-date replay", "At forecast origin M, a value is used only if it was first released by the end of M."),
    ("MASE", "Mean absolute error divided by the in-sample error of a seasonal naive forecast. Below 1 = better than that benchmark."),
    ("Pinball (quantile) loss", "Error measure for quantile forecasts; penalises a quantile that is too high or too low with the right weights."),
    ("Coverage", "Share of actual values that fall inside an interval. An 80% interval should contain about 80%."),
    ("Conformal step (CQR)", "Widens or narrows the intervals using the errors of the previous 24 origins, so that coverage is close to nominal."),
    ("PR-AUC", "Area under the precision–recall curve. Suited to rare events. A random ranking scores the base rate (here 0.074)."),
    ("Recall at a 10% alert budget", "If we flag the 10% of cases with the highest risk, the share of real shortfall signals among them."),
    ("Brier score", "Mean squared error of a probability. Compared with the base-rate Brier to see whether probabilities have skill."),
    ("Holm correction", "A step-down adjustment of p-values that keeps the chance of any false positive among the four tests at 5%."),
]
table(d, [["Term", "Plain explanation"]] + [list(t) for t in terms], [4.8, 10.8], size=10)
d.save(HERE / "Pre_Defense_Speaker_Script.docx")


# ================================================================ 2. Committee Q&A
QA = [
    ("A. Research problem and motivation", [
        ("Why is this problem important for Kyrgyzstan?",
         "Kyrgyzstan imports most of its road fuel from one supplier, and supply shocks have happened.",
         "In 2024 net imports covered about 77% of domestic gasoline use and 86% of diesel use (national energy balance). "
         "Russia supplied about 90% of gasoline import mass in Sep 2025 – Aug 2026; the median 12-month HHI of gasoline suppliers is 0.89. "
         "Russia banned gasoline and diesel exports in September 2023, and Kyrgyzstan banned its own fuel exports in July 2026. "
         "Customs data appear with a lag, so planners see a fall in imports late.",
         "reports/phase2/tables/kyrgyz_import_dependency.csv; /suppliers/KGZ/gasoline (monitor API); research_feasibility_report.md Q6; "
         "config/shock_events.csv; Global Trade Alert (2023); Kun.uz (2026)."),
        ("Why is Kyrgyzstan an appropriate case study?",
         "It is import-dependent, depends on one supplier, and has long, validated monthly data.",
         "Kyrgyzstan is Tier 1 for both products, with 133 of 140 months observed, and it is the only Central Asian Tier 1 country "
         "(Kazakhstan and Uzbekistan are Tier 2; Tajikistan and Turkmenistan have no monthly data). Kyrgyz gasoline mass agrees with the "
         "national energy balance within 3.7% on average over six full years (2018, 2020–2024). It is also the only country where import "
         "dependency can be computed from an official balance.",
         "reports/phase2/research_feasibility_report.md Q2, Q5; reports/phase2/kyrgyz_validation.md."),
        ("Why do you also use other landlocked economies?",
         "One Kyrgyz series is too short to train learned models; pooling similar importers is the hypothesis H1 tests.",
         "A monthly series from 2015 has about 140 observations. Global models learn shared patterns from 44 series in 22 countries. "
         "\"Landlocked\" is the sampling frame (similar logistics: land routes, transit, few suppliers). There is no non-landlocked control "
         "group, so I make no claim that landlocked countries behave differently from coastal ones. The results show that pooling did not "
         "help Kyrgyzstan (H1 not supported), and the median correlation of year-on-year changes across series is close to zero.",
         "research_feasibility_report.md Q4; reports/phase3/results.md (H1)."),
    ]),
    ("B. Literature review and scientific novelty", [
        ("What is the actual scientific novelty of your research?",
         "It is an application and evaluation contribution, not a new algorithm.",
         "As far as the searches to November 2026 show, no study gives a calibrated, publication-lag-aware probabilistic benchmark of "
         "monthly physical fuel imports for landlocked economies, or compares forecast-based screening with concentration screening outside "
         "the Korean study of Kwon and Jeong (2026). The study contributes: an audited open panel, an as-of evaluation that respects release "
         "dates, a pre-registered test of four hypotheses, and an honest report that H1–H3 fail while H4 holds against HHI. Absence from my "
         "searches does not prove absence from the literature, and I say so.",
         "thesis/section1_literature_review.md 1.10; research/literature_review/ (research_gaps.csv)."),
        ("How did you carry out the literature review?",
         "With a staged, logged pipeline: search, screening, verification, extraction.",
         "Searches were logged by source and query; screening and verification produced 184 verified works in papers_master.csv. "
         "Bibliographic data were re-checked against Crossref or DataCite. Some claims rest on abstracts only; they are marked in the draft, "
         "and I am reading the key full texts (Montero-Manso & Hyndman 2021, Romano et al. 2019, Kwon & Jeong 2026). Holm (1979) and "
         "Ke et al. (2017) are not yet checked against Crossref.",
         "research/literature_review/metadata/papers_master.csv; Section 1 verification log; thesis/predefence_checklist.md."),
        ("How is your work different from Kwon and Jeong (2026)?",
         "Different setting, target and output.",
         "They study Korea, a maritime economy, all goods, and rank disruption onsets. I study landlocked fuel importers, monthly physical "
         "fuel imports, and derive a probability from a calibrated forecast distribution, with release lags replayed. Their finding that "
         "concentration ranks poorly agrees with my H4 result (HHI PR-AUC 0.065 against a base rate of 0.074).",
         "Kwon & Jeong (2026); reports/phase3/results.md (H4)."),
    ]),
    ("C. Research questions and hypotheses", [
        ("H1–H3 were not supported. Is the research still valuable?",
         "Yes. They were fixed in advance, so a null result is a finding, not a failure.",
         "H1: for Kyrgyzstan, global LightGBM was 13.8% worse than local LightGBM (95% CI −26.0% to +1.5%), so the required 5% gain is "
         "excluded. H2: small neural nets were worse than LightGBM overall (−12.0%) and in shock windows. H3: supplier and shock information "
         "improved pinball loss by 4.5%, but the interval (−3.0% to +12.4%) includes zero. These results tell planners that simple, "
         "well-calibrated models are as good as complex ones on short fuel panels, which agrees with Hewamalage et al. (2022).",
         "reports/phase3/results.md (Hypotheses table)."),
        ("Why Holm correction?",
         "Four primary tests increase the chance of a false positive; Holm keeps the family-wise error at 5%.",
         "Holm's step-down method is less conservative than Bonferroni and needs no independence assumption. Exploratory analyses "
         "(recalibration, H4 against simple forecasts, strata) are not Holm-adjusted and are labelled exploratory.",
         "reports/phase3/results.md; src/modeling/evaluate.py."),
        ("Did you change any hypothesis after seeing the results?",
         "No. Post-hoc analyses were added, dated and labelled exploratory.",
         "The hypotheses are verbatim from the approved proposal. After the results, I added a Platt recalibration of the probabilities "
         "(2026-11-25) and exploratory H4 benchmarks (R1, R2). Each has an entry in the decision log, and H4 is still tested on the raw "
         "probability. The outcome was renamed \"import-shortfall signal\" to match what customs data can show.",
         "docs/decision_log.md; thesis/section2_aim_objectives.md 2.3, 2.7."),
    ]),
    ("D. Data sources and data reliability", [
        ("How reliable is UN Comtrade for fuel imports?",
         "Reliable enough for Kyrgyz gasoline from 2018, with known weak periods.",
         "Kyrgyz gasoline mass agrees with the energy balance within 3.7% (six full years); partner rows cover at least 90% of import value "
         "in 99.4% of 6,505 series-months. Weak points: 2015–2017 (Russian mirror data about 3× Kyrgyz imports in 2016–17), and 2025–2026, "
         "which are first releases (national figures for all goods run about 9% higher later). A unit-scale error (Bolivian distillates "
         "about 1000× too small in 2019–2021) was kept as reported and tested in a sensitivity run: no verdict changed.",
         "reports/phase2/kyrgyz_validation.md; research_feasibility_report.md Q5, Q6, Q8; reports/phase3/sensitivity/."),
        ("How do you handle missing and unreliable trade data?",
         "Missing months stay missing; they are never interpolated or filled with zero.",
         "Each month has a status (for example not published, mass rejected, value without mass). Absent months are excluded from training "
         "loss and from scoring. Mass comes only from net weight or kilogram quantities with a plausible density; litres and value are never "
         "converted to tonnes. Implausible unit values remove the mass but keep the record. The command verify_data checks that "
         "import_mass_t is never 0.",
         "docs/missing_data_policy.md; docs/methodology.md; src/research/verify.py."),
        ("Why tonnes and not value or litres?",
         "The question is about physical supply; value moves with prices.",
         "Value would rise when prices rise even if fewer tonnes arrive. Litres are reported inconsistently and need a density assumption, "
         "so volume estimates are kept in separate, labelled columns and never enter the target.",
         "docs/methodology.md."),
        ("Why do you say \"distillates\" and not \"diesel\"?",
         "Six-digit HS codes cannot separate diesel, jet fuel and fuel oil.",
         "HS 271019 mixes these products. For Kyrgyzstan, fuel-oil imports rose from 0.2 kt (2021) to 176.3 kt (2024) inside this code, "
         "so \"diesel\" would be an overstatement.",
         "thesis/section3_methods_material.md 3.2; kyrgyz_import_dependency.csv."),
    ]),
    ("E. Methodology and model selection", [
        ("Why probabilistic forecasting instead of point forecasting?",
         "Risk is about the chance of falling below a level; a point forecast cannot give that.",
         "A planner needs to know how likely imports are to fall below 75% of normal. Quantile forecasts give intervals, and the shortfall "
         "probability is read directly from the forecast distribution, without training a classifier on the few labelled events. Proper "
         "scoring rules (Gneiting & Raftery, 2007) let us check whether the distributions are honest.",
         "thesis/section3_methods_material.md 3.5."),
        ("Why are the selected models appropriate?",
         "They form a complexity ladder: each model must beat simpler ones.",
         "Naive, seasonal naive and 12-month mean are lower bounds; ETS and SARIMA are statistical references; LightGBM is strong on short "
         "tabular panels and can be trained locally or globally (H1); a residual MLP and a GRU are small global neural networks (H2). "
         "Random forest, XGBoost, TCN, full N-BEATS and TFT from the proposal were not run, so conclusions about neural models concern only "
         "the MLP and GRU. Hyperparameters are fixed defaults with the same budget for all learned models.",
         "config/settings.yaml → modeling; src/modeling/baselines.py, learners.py; results.md (Limits)."),
        ("How do you prevent data leakage?",
         "Every feature is visible only after its release date (as-of rule).",
         "At origin M a value is used only if its first_released date is on or before the end of M. External indicators are lagged by their "
         "release delay; a shock enters only from its announcement date; annual covariates are excluded; normalisation and tuning use past "
         "data only; unit tests check visibility. Residual risk: values are the latest vintage, so a revised number can be used at the time of "
         "its first release. That is why I call the design pseudo-real-time.",
         "src/modeling/features.py; tests/test_modeling.py; thesis/section3_methods_material.md 3.1, 3.3."),
        ("What is the conformal step and why is it needed?",
         "It corrects the interval width using recent past errors, so stated coverage matches observed coverage.",
         "Conformalised quantile regression (Romano et al., 2019) takes the errors of the previous 24 origins whose outcomes were already "
         "released and widens or narrows the 80% and 95% intervals. Without it, the 80% interval of global LightGBM at h = 3 covered only "
         "67% of outcomes; with it, 86%.",
         "src/modeling/calibrate.py; reports/phase3/results.md (coverage table)."),
    ]),
    ("F. Experimental design and evaluation metrics", [
        ("How do you validate the models?",
         "With rolling-origin out-of-sample evaluation; no random splits.",
         "Expanding window; origins 2021-01 to 2022-12 are used only for calibration and the neural-model choice; 43 test origins from "
         "2023-01 to 2026-07; horizons 1, 3, 6 months and the next-3-month mean. Pairs of models are compared with the HLN-corrected "
         "Diebold–Mariano test; H4 uses a moving-block bootstrap (blocks of 6 origins, 2,000 resamples).",
         "reports/phase3/results.md; thesis/section3_methods_material.md 3.6."),
        ("Why MASE and PR-AUC, and why not MAPE or R²?",
         "MASE compares series of very different size; PR-AUC suits rare events.",
         "MAPE breaks near zero and penalises over- and under-forecasts unequally; R² is not a forecast accuracy measure. MASE = 1 equals the "
         "historical error of a seasonal naive forecast. Shortfall signals occur in 7.4% of cases, so ROC-AUC would look optimistic; "
         "PR-AUC is compared with the base rate (Saito & Rehmsmeier, 2015). The Brier score checks the probability level.",
         "reports/phase3/results.md."),
        ("What does \"recall at a 10% alert budget\" mean?",
         "If you may raise alerts for only 10% of cases, how many real shortfall signals do you catch?",
         "Cases are ranked by risk score; the top 10% are flagged. The forecast probability catches 30% of the signals, HHI 8%.",
         "reports/phase3/results.md (H4)."),
    ]),
    ("G. Preliminary results", [
        ("What does your shortfall indicator actually measure?",
         "The probability that recorded imports over the next three months fall below 75% of their seasonal baseline.",
         "Q is the mean mass of the next three months; B is the mean of the same calendar months in the previous three years. The label is "
         "1[Q/B < 0.75]; 0.70 and 0.80 are sensitivity thresholds. It is a statistical signal on customs records.",
         "thesis/section3_methods_material.md 3.2; .claude/spec.md §2."),
        ("Can you claim that the model predicts physical fuel shortages?",
         "No.",
         "A fall in recorded imports can come from lower demand, stock drawdown, more domestic refining or recording errors. The study does "
         "not observe stocks, consumption or retail availability. The volume labels matched only 13 of 33 documented supply events, about "
         "what chance gives (12.8 expected). The correct description is a ranked watch-list of unusual import declines.",
         "reports/phase2/event_validation.md; reports/phase2_5/statistical_review.md (PR-10)."),
        ("Is H4 useful if the probabilities are not calibrated?",
         "For ranking, yes; as a probability level, not yet.",
         "The forecast ranks signals better than HHI (PR-AUC 0.190 vs 0.065, p < 0.001 Holm). But in exploratory checks it is not "
         "significantly better than simple forecasts (confidence intervals include zero). Raw probabilities are overstated (mean 0.171 vs "
         "base rate 0.074); after recalibration no version beats the base rate on the Brier score by more than about 0.001. "
         "The 861 cases contain only 28 episodes in 12 series, so the evidence is limited.",
         "reports/phase3/results.md (H4, recalibration, R1)."),
        ("Did the model warn of the 2026 gasoline shortage in Bishkek?",
         "This cannot be checked yet.",
         "Comtrade has no Kyrgyz records for June–July 2026 in snapshot 2026-11-02, so the episode is outside the evaluated data. "
         "It will be checked with a later snapshot; I do not claim a result.",
         "research_feasibility_report.md Q8; thesis/section3_methods_material.md 3.9."),
    ]),
    ("H. Limitations and threats to validity", [
        ("What are the limitations of your current dataset?",
         "One snapshot, first-release recent months, mixed HS codes, few documented shocks.",
         "Latest-vintage values with replayed release timing (pseudo-real-time); recent Kyrgyz months are first releases; HS6 mixes "
         "distillates; no Russian mirror data after 2021; no monthly data for AFG, CAF, TCD, MLI, NPL, SMR, TJK, TKM; import dependency only "
         "for Kyrgyzstan, annual.",
         ".claude/spec.md §4 (Accepted limits); reports/phase2/unresolved_issues.md."),
        ("What could bias your evaluation?",
         "Tier selection used the full window, the H1 comparator was chosen on the test block, and there are few episodes.",
         "Tiers were chosen with data that include the test block (a re-screen as of 2022-12 keeps 21 of 22 Tier 1 series; a formal one is "
         "planned). The best local model for H1 was chosen on the test block, which favours the local side. Hyperparameters were not tuned. "
         "Planned robustness checks (COVID exclusion, with/without 2015–17, structural breaks, SHAP, lead time) have not run yet.",
         "thesis/section2_aim_objectives.md 2.7; thesis/predefence_checklist.md §6."),
    ]),
    ("I. Practical application in Kyrgyzstan", [
        ("How could planners use the monitor?",
         "As a monthly watch-list that tells them where to look, not as an automatic alarm.",
         "The dashboard shows forecast fans, the import-shortfall signal with its data age, the supplier mix and documented events. Combined "
         "with stock and consumption data that ministries hold, it can prioritise attention. Because of publication lags it is an early "
         "warning on released data, not a live feed. It is decision support for supply planning only.",
         "src/monitor/dashboard.py; docs/demo_guide.md."),
        ("What data would be needed to predict physical shortages?",
         "Monthly stocks, consumption, domestic production and official monthly fuel tonnage.",
         "The national energy balance is annual and arrives late. Monthly customs or NSC fuel tonnage, refinery output and stock levels "
         "would allow a supply balance. This is listed as additional data collection in the feasibility report.",
         "research_feasibility_report.md Q9."),
    ]),
    ("J. Reproducibility and individual contribution", [
        ("How can another researcher reproduce your experiments?",
         "Clone the repository, install the locked environment, restore the data bundle, run verify_data and reproduce.",
         "Lock files pin every package with SHA-256 hashes (CPU PyTorch). The git-ignored data travel as one checksummed bundle for snapshot "
         "2026-11-02. verify_data checks every file against its recorded hash. reproduce re-runs the feature store and the evaluation in a "
         "sandbox and compares them with the stored results: on 2 December 2026 all compared artifacts were identical (maximum difference 0), "
         "in the author's checkout and in a fresh clone. 134 automated tests pass. Docker is prepared but not yet verified.",
         "petroleum-import-risk/docs/reproducibility.md; reports/engineering/reproduction_check.md."),
        ("What is your individual contribution?",
         "[AUTHOR TO WRITE IN OWN WORDS]",
         "Describe what you personally decided and did: choice of topic and case, the research questions and hypotheses, the data rules "
         "and their sign-off, the decision to report null results, the renaming to \"import-shortfall signal\", the interpretation of results, "
         "and which code you wrote or reviewed. Authorship is shown by the Git commit history. AI assistance must be disclosed separately "
         "(next question). Do not claim work you cannot explain.",
         "Git commit history; docs/decision_log.md."),
        ("How did you use AI tools?",
         "AI tools were used and are disclosed; all outputs were reviewed against the project files.",
         "State the tools, the purposes (for example code development and review, drafting of text and slides, literature search support), "
         "the substantial generated elements, and how you validated them (tests, reproduction check, reading sources). The FEI guideline "
         "requires this disclosure and a combined plagiarism + AI-generated content level of at most 30%. [AUTHOR TO CONFIRM DETAILS]",
         "Diploma_Guideline_FEI_27Oct2026.pdf §5; Appendix 1 §11."),
        ("Why the Scientific Article category and not Full-Stack Development?",
         "The main contribution is a tested research result; the monitor is a supporting artefact.",
         "The category was decided on 2026-11-24. The thesis must lead to a publication on an accepted route (IF > 0 journal, Appendix 2 "
         "preprint server such as arXiv, or peer-reviewed proceedings). The monitor follows good engineering practice but is not the "
         "assessed product.",
         ".claude/spec.md §5–6."),
    ]),
]

d = new_doc("Committee Q&A Preparation",
            f"{TITLE}\nFirst pre-defence, December 2026 · {sum(len(q) for _, q in QA)} questions in 10 categories (A–J)")
d.add_heading("How to answer", level=1)
bullet(d, ["Start with the concise answer (one or two sentences), then give detail only if asked."])
bullet(d, ["When the project has no evidence, say so and name the evidence still needed. Do not guess."])
bullet(d, ["Keep the three distinctions: preliminary vs final results; import-shortfall signal vs physical shortage; ranking vs calibrated probability."])
k = 0
for cat, items in QA:
    d.add_heading(cat, level=1)
    for q, short, detail, ev in items:
        k += 1
        d.add_heading(f"Q{k}. {q}", level=3)
        para(d, [("Concise answer: ", {"b": True, "c": ACC}), short], after=3)
        para(d, [("Technical explanation: ", {"b": True}), detail], after=3)
        para(d, [("Evidence: ", {"b": True, "c": MUTED}), (ev, {"i": True, "c": MUTED})], size=9.5, after=8)
d.save(HERE / "Committee_QA_Preparation.docx")
N_QA = k


# ================================================================ 3. Compliance checklist
EVIDENCE = [
    # claim, source, verified, present
    ("Student: Imanbek Mashrapov; supervisor Dr. Remudin Reshid Mekuria", "proposal/build_pptx.py, build_script_doc.py (approved proposal deck)", "Yes", "Yes"),
    ("Net import dependency 2024: gasoline 0.77, diesel 0.86", "reports/phase2/tables/kyrgyz_import_dependency.csv; feasibility report Q6", "Yes", "Yes"),
    ("Russia ≈ 90% of Kyrgyz gasoline import mass, Sep 2025 – Aug 2026", "Monitor API /suppliers/KGZ/gasoline (share 0.904), from data/research", "Yes", "Yes"),
    ("Median 12-month HHI of Kyrgyz gasoline 0.89", "research_feasibility_report.md Q6", "Yes", "Yes"),
    ("Russia banned gasoline and diesel exports, Sep 2023", "Global Trade Alert (2023), checked 2026-11-25 (Section 1 log)", "Yes (web)", "Yes"),
    ("Kyrgyzstan banned fuel exports, Jul 2026", "Kun.uz (2026-07-15); config/shock_events.csv (2026-07-14)", "Yes (press)", "Yes"),
    ("Publication lags from ~1 month to > 2 years", "research_feasibility_report.md Q8 item 7", "Yes", "Yes"),
    ("Russia ~93% share (proposal figure)", "No checked source", "NOT VERIFIED", "No (90% from data used instead)"),
    ("Details of the 2026 AI-95 shortage in Bishkek", "Press only; no Comtrade data for Jun–Jul 2026", "NOT VERIFIED", "No"),
    ("878 raw Comtrade responses with SHA-256 manifest", "data/raw/un_comtrade/2026-11-02/manifest.jsonl; verify_data", "Yes", "Yes"),
    ("Tier 1: 22 series, 13 countries, 3,021 obs.; Tiers 1+2: 44 series, 22 countries, 5,549 obs.", "research_feasibility_report.md Q4", "Yes", "Yes"),
    ("43 candidate countries", "config/countries.csv (43 rows); .claude/spec.md §2", "Yes", "Yes"),
    ("Kyrgyzstan 133 of 140 months observed; only Central Asian Tier 1 country", "research_feasibility_report.md Q2, Q5", "Yes", "Yes"),
    ("KGZ gasoline vs energy balance 3.7% mean abs. difference (6 full years 2018, 2020–24)", "kyrgyz_validation.md; thesis/predefence_checklist.md §4", "Yes", "Yes"),
    ("Partner rows cover ≥ 90% of value in 99.4% of series-months", "research_feasibility_report.md Q6", "Yes", "Yes"),
    ("37 sourced shock events", "config/shock_events.csv; .claude/spec.md §4", "Yes", "Yes"),
    ("184 verified works in the literature pipeline", "thesis/section1_literature_review.md header; papers_master.csv", "Yes", "Yes"),
    ("43 test origins 2023-01 – 2026-07; calibration origins 2021–2022", "reports/phase3/results.md; Section 3.6", "Yes", "Yes"),
    ("MASE h = 3 for 9 models (e.g. LightGBM global 0.976)", "reports/phase3/results.md (Point accuracy); tables/accuracy.csv", "Yes", "Yes"),
    ("H1 −13.8% (CI −26.0 to +1.5), p Holm 1.000", "reports/phase3/results.md (Hypotheses)", "Yes", "Yes"),
    ("H2 overall −12.0%, shock −12.1%, p Holm 1.000", "reports/phase3/results.md", "Yes", "Yes"),
    ("H3 +4.5% (CI −3.0 to +12.4), p Holm 0.490", "reports/phase3/results.md", "Yes", "Yes"),
    ("H4 PR-AUC 0.190 vs 0.065, base rate 0.074, recall 0.30 vs 0.08, p < 0.001", "reports/phase3/results.md", "Yes", "Yes"),
    ("PR-AUC at thresholds 0.70/0.80 and event label", "reports/phase3/results.md (Shortfall warnings)", "Yes", "Yes"),
    ("Coverage 80%: 0.672 → 0.864; 95%: 0.897 → 0.978 (LightGBM global, h = 3)", "reports/phase3/results.md (coverage)", "Yes", "Yes"),
    ("Raw mean probability 0.171 vs base 0.074; recalibrated no Brier skill", "reports/phase3/results.md (Recalibrated)", "Yes", "Yes"),
    ("28 episodes in 12 series among 861 cases", "reports/phase3/results.md (R2 strata table)", "Yes", "Yes"),
    ("Volume labels matched 13 of 33 documented supply events (≈ 12.8 by chance)", "thesis/section2_aim_objectives.md 2.6 (PR-10)", "Yes", "Yes"),
    ("134 automated tests pass", "Test run 2026-12-02 (reports/engineering/status_report.md)", "Yes", "Yes"),
    ("reproduce: evaluation artifacts identical (max difference 0)", "reports/engineering/reproduction_check.md", "Yes", "Yes"),
    ("Dashboard runs locally (Kyrgyzstan gasoline, amber 31%)", "Screenshot taken 2026-12-02 from the local monitor", "Yes", "Yes (screenshot)"),
    ("Docker deployment works", "Docker engine does not start on author's machine", "NOT VERIFIED", "Stated as not verified"),
    ("\"First\" calibrated lag-aware benchmark for landlocked importers", "Searches to Nov 2026 (Section 1.10); absence ≠ proof", "Conditional", "Yes, with \"as far as the searches show\""),
    ("Hardware details (CPU model, RAM), costs, person-hours", "Not in repository", "NOT VERIFIED", "Backup slide 17 marks them as to be supplied"),
    ("Holm (1979), Ke et al. (2017) bibliographic data", "Not checked against Crossref", "Partly", "Listed on slide 16; check before final"),
]

d = new_doc("Pre-Defence Compliance Checklist",
            f"{TITLE}\nFirst pre-defence, December 2026 · Checked against Diploma_Guideline_FEI_27Oct2026.pdf "
            f"(revised 26 Oct 2026) · Category: Scientific Article (category 5)")

d.add_heading("1. Summary", level=1)
para(d, "The deck (14 main slides, 3 backup slides) covers FEI Sections 1–3 as required for the first pre-defence (40–50% completion). "
        "Results are shown on two slides and labelled preliminary (v1.0 run, one data snapshot). Three elements need the author before the "
        "session: (1) cost, hardware and person-hour figures for the \"funds\" part of Section 3; (2) the individual-contribution and AI-use "
        "answers in the author's own words; (3) rewriting of all AI-assisted text, including this script.")
para(d, f"Deliverables: Pre_Defense_Presentation_December_2026.pptx; Pre_Defense_Speaker_Script.docx; "
        f"Committee_QA_Preparation.docx ({N_QA} questions); this checklist. Generators: build_deck.py, build_docs.py, script_content.py.")

d.add_heading("2. Mapping: FEI requirements → presentation evidence", level=1)
rows = [["FEI requirement (first pre-defence)", "Slide(s)", "Status", "Note"],
        ["Section 1: problem statement", "3", "Covered", "Practical problem, existing approaches, gap, definition"],
        ["Section 1: background and context / market research", "2", "Covered", "Dependency, supplier share, HHI, shocks; chart"],
        ["Section 1: literature / analog review", "3, 6, 16", "Covered", "Analogs (IEA OMR, JODI) on 3; literature table on 6"],
        ["Section 1: existing approaches and limitations; research gap", "3, 6", "Covered", ""],
        ["Section 2: aim", "4", "Covered", ""],
        ["Section 2: specific, measurable objectives", "4", "Covered", "6 objectives from the approved proposal (not cut to 3–5, to stay verbatim)"],
        ["Section 2: research questions and hypotheses", "5", "Covered", "Variables, test and decision rule per hypothesis"],
        ["Section 2: expected scientific and practical contribution", "13, 3", "Covered", "Principal contribution box; practical use in speech"],
        ["Section 3: research design, methodology, model selection", "8", "Covered", "11-step workflow with rationale"],
        ["Section 3: data sources, collection, dataset description, preprocessing", "7", "Covered", "Raw → processed → research → modelling"],
        ["Section 3: system / research architecture", "9", "Covered", "Labelled research prototype"],
        ["Section 3: experimental design, evaluation metrics", "5, 9, 10, 11", "Covered", ""],
        ["Section 3: initial prototype / MVP", "9", "Covered", "Dashboard screenshot (local run)"],
        ["Section 3: infrastructure (facilities) and budget (funds)", "17 (backup)", "Partly", "Costs, hardware, hours to be supplied by the author"],
        ["Sections 4–5 not presented as complete", "10, 11, 12", "Covered", "\"Preliminary\" on both result slides; progress table"],
        ["Scientific Article category reflected", "1, 13", "Covered", "Publication route planned (arXiv); not yet submitted"],
        ["AI-use disclosure", "16", "Covered (draft)", "Author to confirm tools and purposes"],
        ["Student able to explain all content", "—", "Author action", "Rehearse with the script and Q&A"],
        ]
table(d, rows, [5.6, 1.8, 2.0, 6.2], size=9)

d.add_heading("3. Evidence table", level=1)
para(d, "Every number on the slides was traced to a project file. Items marked NOT VERIFIED are not presented as established facts.")
table(d, [["Claim / metric", "Source file", "Verified?", "Presented?"]] + [list(e) for e in EVIDENCE], [5.6, 5.6, 2.0, 2.4], size=8.5)

d.add_heading("4. Missing elements and unverified claims", level=1)
for t in [
    "Funds and facilities: CPU model, RAM, disk, own backtest timing, costs (workstation, electricity, hosting, AI subscription), person-hours per work package. Placeholders exist in thesis Section 3.8–3.10 and on backup slide 17.",
    "Success criteria (Section 2.5) were set after the results and need supervisor approval; the coverage tolerance is still open.",
    "Cleaning and tier rules v1.0 are frozen without supervisor sign-off.",
    "Publication: no article submitted yet; route (journal with IF > 0, Appendix 2 preprint server, or proceedings) to be chosen with the supervisor.",
    "Literature: 16 of about 21 key records were assessed from abstracts only; Holm (1979) and Ke et al. (2017) not checked against Crossref.",
    "Docker deployment and a clean Linux/macOS installation are not verified.",
    "The 2026 Bishkek AI-95 episode cannot be evaluated with the current snapshot and is not presented as a result.",
]:
    bullet(d, [t])

d.add_heading("5. Recommended corrections before the session", level=1)
for t in [
    "Rewrite the speaker script and slide text in your own words; keep numbers and caveats unchanged.",
    "Fill backup slide 17 (right-hand column) and thesis Section 3.10; or say clearly that costs are zero except the listed items.",
    "Rehearse with a timer: target 9–10 minutes for slides 1–14; cut slides 6, 8 and 12 to their key message if the limit is shorter.",
    "Charts are native PowerPoint charts. On a computer with Russian regional settings they show decimal commas (0,976); switch Windows to English (US) number format on the presentation laptop if dots are preferred.",
    "Check that the supervisor agrees with presenting H1–H3 as \"not supported\" and H4 with its three limits.",
    "Bring the data bundle and the reproduction report (reports/engineering/reproduction_check.md) in case of reproducibility questions.",
    "Prepare the answers to \"individual contribution\" and \"AI use\" (Q&A, category J) yourself.",
]:
    bullet(d, [t])

d.add_heading("6. Final academic quality control", level=1)
qc = [
    ("Follows the official FEI structure?", "Yes: slides 2–3, 6 (Section 1), 4–5 (Section 2), 7–9 (Section 3); results only as preliminary."),
    ("Scientific Article category reflected?", "Yes: research questions, hypotheses, tests, literature gap and publication route; monitor is a supporting artefact."),
    ("Research problem clearly formulated?", "Yes (slide 3), with the signal-vs-shortage distinction."),
    ("Research gap supported by literature?", "Yes (slide 6, Section 1.10); framed as \"not found in searches to Nov 2026\"."),
    ("Aim, objectives, questions, hypotheses aligned?", "Yes: objectives 3–5 map to H1–H4; objective statuses are shown honestly."),
    ("Methodology rigorous and reproducible?", "Yes: as-of design, rolling origins, Holm, bootstrap; reproduction check passed. Limits: pseudo-real-time, untuned, tiers on full window."),
    ("Data sources transparent?", "Yes (slide 7, sources on every slide)."),
    ("Results traceable to experiment outputs?", "Yes: every number in the evidence table (Section 3)."),
    ("Limitations acknowledged?", "Yes (slides 11, 12)."),
    ("Individual contribution clear?", "Not yet: the author must state it (Q&A J2)."),
    ("Appropriate for a first pre-defence?", "Yes: focus on Sections 1–3; progress table shows what is still to do."),
    ("Can the student explain every chart, model, metric and component?", "Author action: rehearse; glossary in the speaker script."),
]
table(d, [["Check", "Assessment"]] + [list(q) for q in qc], [6.0, 9.6], size=9.5)
d.save(HERE / "Pre_Defense_Compliance_Checklist.docx")
print("saved 3 documents;", N_QA, "questions")
