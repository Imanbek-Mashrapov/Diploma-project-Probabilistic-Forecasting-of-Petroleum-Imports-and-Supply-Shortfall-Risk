"""Pipeline entry point: python run.py <stage>

Stages, in order: refs, availability, pilot, audit, panel, external, process, reports, load
Phase 2: validation_pull, phase2, events
Phase 3: features, backtest, evaluate (python run.py backtest --only lgbm_global,snaive reruns some models;
  --sensitivity <name> redirects all three to Datasets/modeling/sensitivity/<name>/ and Results/phase3/sensitivity/<name>/)
Article revision (exploratory, decision log 2026-12-19): lgbm_seeds (LightGBM seeds 0-4), robustness (H4 resampling schemes, coverage by
  series and other checks on the stored forecasts; also accepts --sensitivity)
Importer type: importer_type (UN Energy Statistics pages -> sourced importer type, validation only)
Vintage (R3): vintage_pull (raw only, new snapshot), vintage (compare two raw snapshots)
Engineering: verify_data (integrity of the frozen inputs), reproduce (offline re-run of features + evaluate in a
  sandbox, compared with the frozen outputs), stages (list each stage's inputs and outputs)

--offline refuses every stage that would call an external API (Offline / Reproduction mode). Every run is
appended to logs/stage_runs.jsonl with its duration, exit status and configuration.
"""
import argparse
import json
import logging
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone

import pandas as pd

from ETL.ingestion import plans
from ETL.ingestion.comtrade_client import ComtradeClient, QuotaExhausted
from Utils.config import PROCESSED, ROOT, load_countries, load_hs_codes, load_settings
from Utils.logging_config import setup_logging

log = logging.getLogger("run")

# Stage contract: (needs network, required inputs relative to the project root, outputs). Checked before a stage runs,
# so a missing input fails with the stage that produces it instead of a traceback. "{snapshot}" is settings snapshot_id.
STAGES = {
    "refs": (True, [], ["Datasets/raw/reference/", "Datasets/processed/reporter_code_check.csv", "Datasets/processed/hs_edition_check.csv"]),
    "availability": (True, [], ["Datasets/raw/un_comtrade/{snapshot}/availability/"]),
    "pilot": (True, [], ["Datasets/raw/un_comtrade/{snapshot}/bilateral/ (KGZ)"]),
    "audit": (True, [], ["Datasets/raw/un_comtrade/{snapshot}/world_audit/"]),
    "external": (True, [], ["Datasets/raw/{oil_prices,gpr,fx,macroeconomic}/", "Datasets/processed/ext_*.parquet"]),
    "process": (False, ["Datasets/raw/un_comtrade/{snapshot}/manifest.jsonl"], ["Datasets/processed/", "Datasets/analytical/"]),
    "panel": (True, ["Results/country_coverage_report.csv"], ["Datasets/raw/un_comtrade/{snapshot}/bilateral/"]),
    "reports": (False, ["Datasets/analytical/dataset_b_monthly.parquet"], ["Results/*.md", "Results/series_eligibility.csv"]),
    "validation_pull": (True, [], ["Datasets/raw/un_comtrade/{snapshot}/{mirror_russia,annual_world,kgz_all_goods}/"]),
    "phase2": (False, ["Datasets/analytical/dataset_b_monthly.parquet", "Datasets/processed/raw_bilateral_records.parquet",
                       "Results/series_eligibility.csv"], ["Datasets/research/", "docs/*.md (generated)", "Results/phase2/"]),
    "events": (False, ["Datasets/research/petroleum_imports_monthly.parquet", "Results/series_eligibility.csv", "config/shock_events.csv"],
               ["Results/phase2/event_validation.md"]),
    "features": (False, ["Datasets/research/petroleum_imports_monthly.parquet", "Datasets/research/external_indicators_monthly.parquet",
                         "Datasets/research/country_product_coverage.csv", "Results/series_eligibility.csv"], ["Datasets/modeling/features.parquet"]),
    "backtest": (False, ["Datasets/modeling/features.parquet"], ["Datasets/modeling/forecasts_raw.parquet"]),
    "evaluate": (False, ["Datasets/modeling/forecasts_raw.parquet", "Datasets/modeling/features.parquet"],
                 ["Datasets/modeling/forecasts.parquet", "Results/phase3/"]),
    "lgbm_seeds": (False, ["Datasets/modeling/forecasts_raw.parquet", "Datasets/modeling/features.parquet"],
                   ["Datasets/modeling/sensitivity/lgbm_seeds/", "Results/phase3/sensitivity/lgbm_seeds/"]),
    "robustness": (False, ["Datasets/modeling/forecasts_raw.parquet", "Datasets/modeling/features.parquet"], ["Results/phase3/robustness/"]),
    "importer_type": (True, ["Results/series_eligibility.csv"], ["Datasets/raw/unsd_energy/<importer_type.snapshot_id>/",
                      "Results/phase2/importer_type_unsd.md", "Results/phase2/tables/{importer_type_unsd,unsd_fuel_flows}.csv"]),
    "vintage_pull": (True, [], ["Datasets/raw/un_comtrade/<vintage.snapshot_id>/"]),
    "vintage": (False, ["Datasets/raw/un_comtrade/{snapshot}/manifest.jsonl"], ["Results/phase3/vintage_comparison.md"]),
    "mirror_kgz_pull": (True, [], ["Datasets/raw/un_comtrade/<mirror_kgz.snapshot_id>/"]),
    "mirror_kgz": (False, ["Datasets/raw/un_comtrade/{snapshot}/manifest.jsonl"], ["Results/phase3/mirror_kgz/"]),
    "load": (False, ["Datasets/research/petroleum_imports_monthly.parquet"], ["PostgreSQL (DATABASE_URL)"]),
    "verify_data": (False, [], ["stdout", "optional --json report"]),
    "reproduce": (False, ["Datasets/modeling/forecasts_raw.parquet", "Datasets/research/petroleum_imports_monthly.parquet"],
                  ["Datasets/reproduction/<timestamp>/", "Results/engineering/reproduction_check.md"]),
    "stages": (False, [], ["stdout"]),
}
PRODUCER = {"Datasets/raw/un_comtrade": "the frozen data bundle (docs/data_integrity.md) or the online stages",
            "Datasets/analytical": "process", "Datasets/processed": "process", "Results/series_eligibility.csv": "reports",
            "Results/country_coverage_report.csv": "process", "Datasets/research": "phase2 (or the frozen data bundle)",
            "Datasets/modeling/features.parquet": "features", "Datasets/modeling/forecasts_raw.parquet": "backtest (or the frozen data bundle)"}


def missing_inputs(stage, settings):
    out = []
    for rel in STAGES[stage][1]:
        rel = rel.replace("{snapshot}", settings["snapshot_id"])
        if not (ROOT / rel).exists():
            src = next((v for k, v in PRODUCER.items() if rel.startswith(k)), "an earlier stage")
            out.append(f"{rel} (produced by: {src})")
    return out


def git_commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True, timeout=10).stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def record_run(entry):
    (ROOT / "logs").mkdir(exist_ok=True)
    with open(ROOT / "logs" / "stage_runs.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, default=str) + "\n")


def run_tasks(client, dataset, tasks, label):
    """Run a task list. Failures are counted and reported, never skipped silently."""
    counts = {}
    total = len(tasks)
    i = 0
    try:
        for i, params in enumerate(tasks, 1):
            status = client.fetch(dataset, params)
            counts[status] = counts.get(status, 0) + 1
            if i % 50 == 0 or i == total:
                log.info("%s %d/%d %s calls=%d", label, i, total, counts, client.calls)
    except QuotaExhausted as e:
        log.error("%s stopped on quota after %d/%d tasks: %s. Rerun to resume.", label, i - 1, total, str(e)[:160])
        counts["stopped_on_quota"] = total - (i - 1)
    log.info("%s finished: %s", label, counts)
    return counts


def stage_refs(settings):
    client = ComtradeClient(settings)
    for name in ["Reporters", "partnerAreas", "QuantityUnits", "H3", "H4", "H5", "H6"]:
        client.reference(name)
    reporters = {r["reporterCode"]: r for r in client.reference("Reporters")["results"]}
    rows = []
    for c in load_countries().itertuples():
        ref = reporters.get(c.comtrade_code)
        rows.append({"iso3": c.iso3, "comtrade_code": c.comtrade_code, "in_reporter_list": ref is not None,
                     "ref_iso": ref and ref.get("reporterCodeIsoAlpha3"), "ref_desc": ref and ref.get("reporterDesc"),
                     "ref_note": ref and ref.get("reporterNote")})
    check = pd.DataFrame(rows)
    PROCESSED.mkdir(exist_ok=True)
    check.to_csv(PROCESSED / "reporter_code_check.csv", index=False)
    log.info("reporter check: %d of %d found; iso mismatches: %s", check.in_reporter_list.sum(), len(check),
             check[check.iso3 != check.ref_iso][["iso3", "ref_iso", "ref_desc"]].values.tolist())
    hs_rows = []
    for ed in ["H3", "H4", "H5", "H6"]:
        ids = {str(r["id"]): r["text"] for r in client.reference(ed)["results"]}
        for code in load_hs_codes().hs_code:
            hs_rows.append({"edition": ed, "hs_code": code, "exists": code in ids, "text": ids.get(code)})
    hs = pd.DataFrame(hs_rows)
    hs.to_csv(PROCESSED / "hs_edition_check.csv", index=False)
    log.info("hs existence by edition:\n%s", hs.pivot(index="hs_code", columns="edition", values="exists").to_string())


def stage_availability(settings):
    client = ComtradeClient(settings)
    out = client.root / "availability"
    out.mkdir(exist_ok=True)
    for c in load_countries().itertuples():
        f = out / f"{c.iso3}.json"
        if not f.exists():
            f.write_text(json.dumps(client.availability(c.comtrade_code)), encoding="utf-8")
    log.info("availability saved for %d reporters", len(list(out.glob("*.json"))))


def stage_pilot(settings):
    client = ComtradeClient(settings)
    tasks = plans.bilateral_tasks([417], plans.window(settings["pilot_window"]), load_hs_codes().hs_code.tolist(),
                                  settings["flows"]["pilot"], client.limits["periods_per_call"])
    run_tasks(client, "bilateral", tasks, "pilot")


def stage_audit(settings):
    client = ComtradeClient(settings)
    codes = load_hs_codes().query("in_target == 1 or hs_code == '2710'").hs_code.tolist()
    reporters = load_countries().comtrade_code.tolist()
    run_tasks(client, "world_audit", plans.world_tasks(reporters, plans.window(settings["window"]), codes), "audit")


def stage_panel(settings):
    from ETL.preprocessing.harmonization import panel_reporters
    client = ComtradeClient(settings)
    reporters = panel_reporters()
    flows = settings["flows"]["panel_keyed" if client.mode == "keyed" else "panel_preview"]
    tasks = plans.bilateral_tasks(reporters, plans.window(settings["screening"]["window"]), load_hs_codes().hs_code.tolist(),
                                  flows, client.limits["periods_per_call"])
    log.info("panel: %d reporters, %d tasks, mode=%s", len(reporters), len(tasks), client.mode)
    run_tasks(client, "bilateral", tasks, "panel")


def stage_validation_pull(settings):
    """Extra Comtrade data for validation: Russian mirror exports and annual totals. Needs a key."""
    client = ComtradeClient(settings)
    if client.mode != "keyed":
        raise SystemExit("validation_pull needs UN_COMTRADE_PRIMARY_KEY in .env")
    fuels = "271011,271012,271019,271020,271112,271113,271119"
    filters = plans.TOTAL_FILTERS
    partners = ",".join(str(c) for c in load_countries().comtrade_code)
    mirror = [{"reporterCode": 643, "period": ",".join(str(y * 100 + m) for m in range(1, 13)), "cmdCode": fuels, "flowCode": "X", "partnerCode": partners, **filters}
              for y in range(2015, 2023)]
    run_tasks(client, "mirror_russia", mirror, "mirror")
    reporters = ",".join(str(c) for c in load_countries().comtrade_code)
    annual = [{"reporterCode": reporters, "period": str(y), "cmdCode": "2710," + fuels, "flowCode": "M", "partnerCode": 0, **filters} for y in range(2015, 2026)]
    counts = {}
    for params in annual:
        status = client.fetch("annual_world", params, settings["comtrade"]["annual_path"])
        counts[status] = counts.get(status, 0) + 1
    log.info("annual finished: %s", counts)
    totals = [{"reporterCode": 417, "period": ",".join(str(y * 100 + m) for m in range(1, 13)), "cmdCode": "TOTAL", "flowCode": "M", "partnerCode": 0, **filters} for y in (2023, 2024, 2025, 2026)]
    run_tasks(client, "kgz_all_goods", totals, "kgz_all_goods")


def live_origin(settings):
    """Last complete month before the snapshot date: the newest origin the data can support."""
    return (pd.Timestamp(settings["snapshot_id"]).to_period("M") - 1).to_timestamp()


def print_stages(settings):
    for name, (net, ins, outs) in STAGES.items():
        print(f"{name:<16} {'online ' if net else 'offline'}  in: {', '.join(ins).replace('{snapshot}', settings['snapshot_id']) or '-'}")
        print(f"{'':<25}out: {', '.join(outs).replace('{snapshot}', settings['snapshot_id'])}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=list(STAGES))
    parser.add_argument("--only", help="comma-separated model names for the backtest stage (reproduce: models to re-run in the sandbox)")
    parser.add_argument("--sensitivity", help="named sensitivity from settings modeling.sensitivities (features, backtest, evaluate); default = v1.0 run")
    parser.add_argument("--offline", action="store_true", help="refuse stages that need network access (reproduction mode)")
    parser.add_argument("--scope", default="all", choices=["all", "research", "raw", "modeling", "content"], help="verify_data: what to check")
    parser.add_argument("--json", help="verify_data: also write the result as JSON to this path")
    args = parser.parse_args()
    stage = args.stage
    settings = load_settings()  # loads .env first, so the log filter knows the keys to mask
    if stage == "stages":
        print_stages(settings)
        return 0
    setup_logging(stage)
    if args.offline and STAGES[stage][0]:
        log.error("stage %s calls an external API and --offline was given; run it without --offline (online / data refresh mode)", stage)
        return 2
    missing = missing_inputs(stage, settings)
    if missing:
        log.error("stage %s cannot start; missing inputs:\n  %s", stage, "\n  ".join(missing))
        return 2
    t0, started = time.perf_counter(), datetime.now(timezone.utc)
    entry = {"stage": stage, "args": {k: v for k, v in vars(args).items() if k != "stage" and v not in (None, False)},
             "started_at": started.isoformat(timespec="seconds"), "snapshot_id": settings["snapshot_id"],
             "rules_version": settings.get("modeling", {}).get("rules_version"), "git_commit": git_commit(),
             "python": platform.python_version(), "platform": platform.platform()}
    code = 1
    try:
        code = dispatch(stage, args, settings) or 0
        return code
    except FileNotFoundError as e:
        log.error("stage %s failed: input file not found: %s. Run `python run.py stages` to see which stage produces it.", stage, e.filename or e)
        code = 2
        return code
    finally:
        entry.update(seconds=round(time.perf_counter() - t0, 1), exit_code=code)
        record_run(entry)
        log.info("stage %s finished in %.1fs with exit code %s", stage, entry["seconds"], code)


def dispatch(stage, args, settings):
    stages = {"refs": stage_refs, "availability": stage_availability, "pilot": stage_pilot, "audit": stage_audit, "panel": stage_panel, "validation_pull": stage_validation_pull}
    if stage == "external":
        from ETL.ingestion.external_data_client import collect_all
        collect_all(settings)
    elif stage == "process":
        from ETL.preprocessing.harmonization import build_all
        build_all(settings)
    elif stage == "reports":
        from ETL.preprocessing.validation import build_reports
        build_reports(settings)
    elif stage == "phase2":
        from ETL.research.pipeline import run
        run(settings)
    elif stage == "events":
        from ETL.research.events import run as run_events
        from Utils.config import DATA, REPORTS
        run_events(pd.read_parquet(DATA / "research" / "petroleum_imports_monthly.parquet"), pd.read_csv(REPORTS / "series_eligibility.csv"))
    elif stage == "features":
        from Models.features import store
        store(settings, last_origin=live_origin(settings), sensitivity=args.sensitivity)
    elif stage == "backtest":
        from Models.backtest import run as run_backtest
        run_backtest(settings, live_origin(settings), set(args.only.split(",")) if args.only else None, sensitivity=args.sensitivity)
    elif stage == "evaluate":
        from Models.evaluate import run as run_evaluate
        run_evaluate(settings, sensitivity=args.sensitivity)
    elif stage == "lgbm_seeds":
        from Models.seeds import run as run_seeds
        run_seeds(settings, live_origin(settings))
    elif stage == "robustness":
        from Models.robustness import run as run_robustness
        run_robustness(settings, sensitivity=args.sensitivity)
    elif stage == "importer_type":
        from ETL.ingestion.unsd_energy_client import run as run_importer_type
        run_importer_type(settings)
    elif stage == "vintage_pull":
        from ETL.research.vintage import pull
        pull(settings)
    elif stage == "vintage":
        from ETL.research.vintage import run as run_vintage
        run_vintage(settings)
    elif stage == "mirror_kgz_pull":
        from ETL.research.mirror_kgz import pull as pull_mirror
        pull_mirror(settings)
    elif stage == "mirror_kgz":
        from ETL.research.mirror_kgz import run as run_mirror
        run_mirror(settings)
    elif stage == "load":
        from ETL.database.load import load_all
        load_all()
    elif stage == "verify_data":
        from ETL.research.verify import run as run_verify
        return run_verify(settings, scope=args.scope, json_path=args.json)
    elif stage == "reproduce":
        from Models.reproduce import run as run_reproduce
        return run_reproduce(settings, live_origin(settings), models=args.only.split(",") if args.only else None)
    else:
        stages[stage](settings)


if __name__ == "__main__":
    sys.exit(main())
