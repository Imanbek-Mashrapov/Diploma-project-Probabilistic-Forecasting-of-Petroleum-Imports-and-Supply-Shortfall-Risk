"""Inderscience Harvard style: citation labels and the alphabetical reference list, built from Revision_2026-12-20/manuscript/refs.bib.

Format: 'Inderscience-Publishers-Author-References-Guide-2023.pdf'. URLs longer than 90 characters are cut to the main site, as the guide asks.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REV = HERE.parents[1] / "Revision_2026-12-20" / "manuscript"
sys.path.insert(0, str(REV))
import build as B  # noqa: E402

SEEN = "20 December 2026"  # every page below was opened on this date (reference_check.md; spglobal2025 and the English NSC page again for this version)
ORG = {"comtrade2026": ("United Nations Statistics Division (UNSD)", "UNSD"), "unsd_energy": ("United Nations Statistics Division (UNSD)", "UNSD"),
       "nsc2026": ("National Statistical Committee of the Kyrgyz Republic (NSC)", "NSC"), "iea2022": ("International Energy Agency (IEA)", "IEA"),
       "eia_brent": ("U.S. Energy Information Administration (EIA)", "EIA"),
       "ohrlls": ("United Nations Office of the High Representative for the Least Developed Countries, Landlocked Developing Countries and Small Island Developing States (UN-OHRLLS)", "UN-OHRLLS")}
# web sources: (date of the item, site or form, access date); data sets keep the date on which the data were retrieved
WEB = {"iea2022": ("", "IEA, Paris", SEEN), "gta2023": ("", "", SEEN), "enerdata2024": ("29 February", "", SEEN), "meduza2025": ("29 July", "", SEEN), "spglobal2025": ("17 November", "", SEEN),
       "kwan2026": ("17 July", "*The Times of Central Asia*", SEEN), "kunuz2026": ("15 July", "", SEEN), "nsc2026": ("", "Bishkek (in Russian)", SEEN), "comtrade2026": ("", "", "2 November 2026"),
       "unsd_energy": ("", "", "13 December 2026"), "ohrlls": ("", "", "19 December 2026"), "eia_brent": ("", "", "2 November 2026")}
TITLES = {"nsc2026": "Fuel and Energy Balance, 2024 Edition", "ohrlls": "List of Landlocked Developing Countries"}
URLS = {"nsc2026": "https://stat.gov.kg/en/publications/toplivno-energeticheskij-balans/"}
PUBLISHER = {"cho2014": "Association for Computational Linguistics, Stroudsburg, PA", "ke2017": "Curran Associates, Red Hook, NY", "romano2019": "Curran Associates, Red Hook, NY",
             "grinsztajn2022": "Neural Information Processing Systems Foundation, San Diego, CA", "zaffran2022": "PMLR", "oreshkin2019": ""}
BIB = B.parse_bib(REV / "refs.bib")
SUFFIX = {"comtrade2026": "a", "unsd_energy": "b"}


def person(name):
    """'B. van Merriënboer' -> ('van Merriënboer', 'B.')"""
    parts = B.detex(name.strip()).split()
    k = next(i for i, p in enumerate(parts) if not p.endswith("."))
    return " ".join(parts[k:]), "".join(parts[:k])


def people(key):
    a = BIB[key][1]["author"]
    return None if a.startswith("{") else [person(x) for x in a.split(" and ")]


def who(key):
    """Author part of an in-text citation."""
    if key in ORG:
        return ORG[key][1]
    p = people(key)
    if p is None:
        return B.detex(BIB[key][1]["author"])
    return p[0][0] if len(p) == 1 else f"{p[0][0]} and {p[1][0]}" if len(p) == 2 else f"{p[0][0]} et al."


def year(key):
    return BIB[key][1]["year"] + SUFFIX.get(key, "")


def sort_key(key):
    p = people(key)
    full = ", ".join(" ".join(x) for x in p) if p else who(key) if key not in ORG else ORG[key][0]
    return (full.lower(), year(key))


def ordered(group):
    return sorted((k.strip() for k in group.split(",")), key=lambda k: (who(k).lower(), year(k)))


def cite(group):
    if group.startswith("@"):
        return f"({year(group[1:])})"
    return "(" + "; ".join(f"{who(k)}, {year(k)}" for k in ordered(group)) + ")"


def short(url):
    return url if len(url) <= 90 else re.match(r"https?://[^/]+/", url).group(0)


def authors(key):
    if key in ORG:
        return ORG[key][0]
    p = people(key)
    if p is None:
        return B.detex(BIB[key][1]["author"])
    n = [f"{s}, {i}" for s, i in p]
    return n[0] if len(n) == 1 else ", ".join(n[:-1]) + " and " + n[-1]


def reference(key):
    """Reference text with *italic* markup and the link (or None) that ends it."""
    kind, f = BIB[key]
    t = B.detex(f["title"]).replace(" [in Russian]", "")
    url = URLS.get(key, f.get("url", ""))
    doi = url.replace("https://doi.org/", "") if url.startswith("https://doi.org/") else None
    pages = B.detex(f.get("pages", ""))
    pp = (", pp." if "–" in pages else ", p.") + pages if pages else ""
    head = f"{authors(key)} ({year(key)}) "
    if kind == "article":
        s = head + f"‘{t}’, *{B.detex(f['journal'])}*, Vol. {f['volume']}" + (f", No. {f['number']}" if "number" in f else "") + pp
    elif kind == "inproceedings":
        s = head + f"‘{t}’, in *{B.detex(f['booktitle'])}*" + (f", {PUBLISHER[key]}" if PUBLISHER[key] else "") + pp
    elif key == "intarasat2026":
        s = head + f"‘{t}’, preprint, not peer reviewed, Research Square"
    else:
        date, site, seen = WEB[key]
        s = head + (f"‘{t}’" if date else f"*{TITLES.get(key, t)}*") + (f", {site}" if site else "") + (f", {date}" if date else "") + " [online]"
        return s + " ", short(url), f" (accessed {seen})."
    if doi:
        return s + ", DOI: ", url, "."
    if url:
        return s + " [online] ", short(url), f" (accessed {SEEN})."
    return s + ".", None, ""
