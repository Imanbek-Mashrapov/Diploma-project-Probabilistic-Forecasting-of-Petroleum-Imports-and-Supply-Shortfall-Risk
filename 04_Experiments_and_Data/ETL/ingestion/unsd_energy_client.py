"""UN Energy Statistics Database (UNSD, via UNdata EDATA): annual fuel balances used to source the importer type.

The SDMX API (data.un.org/WS) returned server errors on 2026-12-13, so the server-rendered UNdata record pages are
stored instead: one page per (country, commodity, transaction), unmodified, with a JSONL manifest. A page holds at most
a few dozen yearly rows, well under the page size, and the parser checks the row count against the page's record count.

Validation and classification only: nothing here is a model feature.
"""
import hashlib
import json
import logging
import re
import time
from datetime import datetime, timezone
from html import unescape

import pandas as pd
import requests

from Utils.config import RAW, load_countries

log = logging.getLogger(__name__)
UA = {"User-Agent": "research-pipeline"}
URL = "https://data.un.org/Data.aspx?d=EDATA&f=cmID%3a{cm}%3bcrID%3a{area}%3btrID%3a{tr}"
# UNdata area ids follow the Comtrade codes for every candidate (Switzerland is 757 in both, checked 2026-12-13).
M49_OVERRIDE = {}
ROW = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S)
CELL = re.compile(r"<td[^>]*>(.*?)</td>", re.S)
COUNT = re.compile(r'spanRecordCountB">(\d+)<')


def raw_dir(settings):
    return RAW / "unsd_energy" / settings["importer_type"]["snapshot_id"]


def area_code(country):
    return M49_OVERRIDE.get(country.iso3, int(country.comtrade_code))


def pull(settings, pause=1.0):
    """Download every page not yet in the manifest (resumable)."""
    cfg = settings["importer_type"]
    out = raw_dir(settings)
    out.mkdir(parents=True, exist_ok=True)
    manifest = out / "manifest.jsonl"
    done = set()
    if manifest.exists():
        done = {json.loads(line)["file"] for line in manifest.read_text(encoding="utf-8").splitlines() if line.strip()}
    with manifest.open("a", encoding="utf-8") as mf:
        for c in load_countries().itertuples():
            for cm in cfg["commodities"]:
                for tr in cfg["transactions"]:
                    if cfg["commodities"][cm] == "crude_oil" and cfg["transactions"][tr] != "production":
                        continue  # crude is only used for its production
                    name = f"{c.iso3}_{cm}_{tr}.html"
                    if name in done:
                        continue
                    url = URL.format(cm=cm, area=area_code(c), tr=tr)
                    r = requests.get(url, headers=UA, timeout=120)
                    r.raise_for_status()
                    (out / name).write_bytes(r.content)
                    m = COUNT.search(r.text)
                    mf.write(json.dumps({"file": name, "iso3": c.iso3, "commodity": cm, "transaction": tr, "url": url,
                                         "records": int(m.group(1)) if m else None, "sha256": hashlib.sha256(r.content).hexdigest(),
                                         "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}) + "\n")
                    mf.flush()
                    time.sleep(pause)
    log.info("UNSD energy pages in %s", out)


def _text(cell):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "", cell))).strip()


def parse_page(html):
    """Rows of one record page: country, commodity-transaction label, year, unit, value, footnote."""
    rows = []
    for tr in ROW.findall(html):
        cells = [_text(c) for c in CELL.findall(tr)]
        if len(cells) >= 5 and re.fullmatch(r"\d{4}", cells[2]) and cells[3].startswith("Metric tons"):
            rows.append({"area": cells[0], "label": cells[1], "year": int(cells[2]), "unit": cells[3],
                         "value": float(cells[4].replace(",", "")), "footnote": cells[5] if len(cells) > 5 else ""})
    return rows


def load(settings):
    """All stored pages as one long table, thousand tonnes. Fails if a page lost rows."""
    cfg = settings["importer_type"]
    out = raw_dir(settings)
    entries = [json.loads(line) for line in (out / "manifest.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    frames = []
    for e in entries:
        rows = parse_page((out / e["file"]).read_text(encoding="utf-8"))
        if e["records"] is not None and len(rows) != e["records"]:
            raise ValueError(f"{e['file']}: parsed {len(rows)} rows, page reports {e['records']}")
        if len({r["label"] for r in rows}) > 1 or len({r["year"] for r in rows}) != len(rows):
            raise ValueError(f"{e['file']}: the page holds more than one series, so the filter was not applied")
        for r in rows:
            if r["unit"] != "Metric tons, thousand":
                raise ValueError(f"{e['file']}: unexpected unit {r['unit']}")
            frames.append({"iso3": e["iso3"], "commodity": cfg["commodities"][e["commodity"]],
                           "flow": cfg["transactions"][e["transaction"]], "year": r["year"], "kt": r["value"],
                           "footnote": r["footnote"]})
    return pd.DataFrame(frames)


def classify(flows, settings):
    """Importer type per country from summed flows over the window (rule in settings importer_type).

    net import share = (imports - exports) / supply, for motor gasoline plus gas/diesel oil together;
    strict_importer if it is at least strict_min_net_import_share; otherwise producer if mean crude
    production is at least producer_min_crude_kt, else refiner. Too few years -> unclassified.
    """
    cfg = settings["importer_type"]
    y0, y1 = cfg["years"]
    f = flows[flows.year.between(y0, y1)]
    fuels = f[f.commodity.isin(["motor_gasoline", "gas_diesel_oil"])]
    wide = fuels.pivot_table(index=["iso3", "year"], columns=["commodity", "flow"], values="kt", aggfunc="sum")
    out = []
    for c in load_countries().itertuples():
        rec = {"iso3": c.iso3, "country": c.name, "type_hand_assigned": c.importer_type_provisional}
        sub = wide.loc[c.iso3] if c.iso3 in wide.index.get_level_values(0) else pd.DataFrame()
        supply_ok = [y for y in sub.index if all(pd.notna(sub.loc[y].get((p, "supply"))) for p in ("motor_gasoline", "gas_diesel_oil"))]
        tot = {}
        for flow in ("production", "imports", "exports", "supply"):
            cols = [(p, flow) for p in ("motor_gasoline", "gas_diesel_oil") if (p, flow) in sub.columns]
            tot[flow] = float(sub.loc[supply_ok, cols].sum().sum()) if supply_ok and cols else float("nan")
        crude = f[(f.iso3 == c.iso3) & (f.commodity == "crude_oil") & (f.flow == "production")]
        rec.update(years=len(supply_ok), production_kt=tot["production"], imports_kt=tot["imports"],
                   exports_kt=tot["exports"], supply_kt=tot["supply"],
                   crude_production_kt_per_year=float(crude.kt.sum() / (y1 - y0 + 1)))
        # sensitivity: imports as a share of the two sources (imports + production); ignores stocks and bunkers
        rec["import_share_of_sources"] = (tot["imports"] / (tot["imports"] + tot["production"])
                                          if tot["imports"] + tot["production"] > 0 else float("nan"))
        if len(supply_ok) < cfg["min_years"] or not tot["supply"] > 0:
            rec.update(net_import_share=float("nan"), type_unsd="unclassified")
        else:
            share = (tot["imports"] - tot["exports"]) / tot["supply"]
            rec["net_import_share"] = share
            if share >= cfg["strict_min_net_import_share"]:
                rec["type_unsd"] = "strict_importer"
            elif rec["crude_production_kt_per_year"] >= cfg["producer_min_crude_kt"]:
                rec["type_unsd"] = "producer"
            else:
                rec["type_unsd"] = "refiner"
        out.append(rec)
    res = pd.DataFrame(out)
    res["agrees"] = res.type_unsd.eq(res.type_hand_assigned).where(res.type_unsd.ne("unclassified"))
    return res


def run(settings, download=True):
    """Stage importer_type: pull (resumable), classify, write the table and a short report."""
    from Utils.config import REPORTS
    if download:
        pull(settings)
    flows = load(settings)
    res = classify(flows, settings)
    eligible = set(pd.read_csv(REPORTS / "series_eligibility.csv").query("eligible").iso3)
    res.insert(2, "in_model_panel", res.iso3.isin(eligible))
    out = REPORTS / "phase2"
    flows.to_csv(out / "tables" / "unsd_fuel_flows.csv", index=False)
    res.to_csv(out / "tables" / "importer_type_unsd.csv", index=False)
    cfg = settings["importer_type"]
    y0, y1 = cfg["years"]
    show = res.assign(net_import_share=res.net_import_share.round(3), import_share_of_sources=res.import_share_of_sources.round(3),
                      crude_production_kt_per_year=res.crude_production_kt_per_year.round(0))
    cols = ["iso3", "country", "in_model_panel", "years", "net_import_share", "import_share_of_sources", "crude_production_kt_per_year",
            "type_hand_assigned", "type_unsd", "agrees"]

    def table(df):
        return "\n".join(["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)] +
                         ["| " + " | ".join("" if pd.isna(v) else str(v) for v in r) + " |" for r in df[cols].itertuples(index=False)])

    panel = show[show.in_model_panel]
    text = f"""# Importer type from the UN Energy Statistics Database

Generated by `run.py importer_type`. Source: UN Energy Statistics Database (UNSD), UNdata dataset EDATA, pages retrieved
{cfg['snapshot_id']} and stored in `Datasets/raw/unsd_energy/{cfg['snapshot_id']}/`. Validation only: not a model feature.

Rule (settings `importer_type`): over {y0}-{y1}, net import share = (imports - exports) / supply of motor gasoline plus
gas/diesel oil, summed over the years in which both have a supply figure. `strict_importer` if the share is at least
{cfg['strict_min_net_import_share']}; otherwise `producer` if mean crude production is at least {cfg['producer_min_crude_kt']} kt a year,
else `refiner`. Fewer than {cfg['min_years']} usable years: `unclassified`.

`import_share_of_sources` = imports / (imports + production) is a sensitivity that ignores stock changes and bunkers.
Only the `strict_importer` flag is used downstream (the strict-importer ablation and the R2 strata); the producer /
refiner split is descriptive, and its crude bar does not separate crude producers from large refiners that also
produce some crude.

## Modelling panel ({len(panel)} countries)

Agreement with the hand-assigned type: {int(panel.agrees.sum())} of {int(panel.agrees.notna().sum())} classified.

{table(panel)}

## Other candidates

{table(show[~show.in_model_panel])}
"""
    (out / "importer_type_unsd.md").write_text(text, encoding="utf-8")
    log.info("importer type: %d of %d panel countries agree with the hand-assigned type", int(panel.agrees.sum()), int(panel.agrees.notna().sum()))
    return res
