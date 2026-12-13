"""Tests for the UNSD page parser and the importer-type rule. Synthetic data only."""
import pandas as pd
import pytest

from ETL.ingestion import unsd_energy_client as ue

pytestmark = pytest.mark.unit

SETTINGS = {"importer_type": {"years": [2015, 2024], "strict_min_net_import_share": 0.90, "producer_min_crude_kt": 100,
                              "min_years": 5, "commodities": {}, "transactions": {}}}


def page(rows, count=None):
    body = "".join(f"<tr class='x'><td>Kyrgyzstan</td><td>Motor Gasoline - Production</td><td>{y}</td>"
                   f"<td>Metric tons,  thousand</td><td>{v}</td><td>&nbsp;</td></tr>" for y, v in rows)
    return f'<span id="spanRecordCountB">{count if count is not None else len(rows)}</span><table>{body}</table>'


def test_parse_page_reads_rows_and_normalises_unit():
    rows = ue.parse_page(page([(2024, "1,156"), (2023, 26)]))
    assert [(r["year"], r["value"]) for r in rows] == [(2024, 1156.0), (2023, 26.0)]
    assert rows[0]["unit"] == "Metric tons, thousand" and rows[0]["footnote"] == ""


def flows(iso3, imports, exports, production, crude=0.0, years=range(2015, 2025)):
    out = []
    for y in years:
        for p in ("motor_gasoline", "gas_diesel_oil"):
            out += [{"iso3": iso3, "commodity": p, "flow": f, "year": y, "kt": v} for f, v in
                    (("imports", imports), ("exports", exports), ("production", production), ("supply", imports - exports + production))]
        out.append({"iso3": iso3, "commodity": "crude_oil", "flow": "production", "year": y, "kt": crude})
    return out


@pytest.fixture
def countries(monkeypatch):
    df = pd.DataFrame({"iso3": ["AAA", "BBB", "CCC", "DDD"], "name": list("abcd"),
                       "importer_type_provisional": ["strict_importer", "strict_importer", "refiner", "producer"]})
    monkeypatch.setattr(ue, "load_countries", lambda: df)


def test_classify_applies_the_rule(countries):
    data = pd.DataFrame(flows("AAA", 95, 0, 5) + flows("BBB", 80, 0, 20, crude=50) + flows("CCC", 50, 10, 60, crude=500)
                        + flows("DDD", 100, 0, 0, years=range(2015, 2018)))
    res = ue.classify(data, SETTINGS).set_index("iso3")
    assert res.loc["AAA", "type_unsd"] == "strict_importer" and res.loc["AAA", "net_import_share"] == pytest.approx(0.95)
    assert res.loc["BBB", "type_unsd"] == "refiner"        # share 0.80, crude below the producer bar
    assert res.loc["CCC", "type_unsd"] == "producer"
    assert res.loc["DDD", "type_unsd"] == "unclassified"   # three years only
    assert res.loc["AAA", "agrees"] == True and res.loc["BBB", "agrees"] == False and pd.isna(res.loc["DDD", "agrees"])
