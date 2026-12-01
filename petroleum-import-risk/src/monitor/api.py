"""Fuel Import Risk Monitor API. Run: uvicorn src.monitor.api:app --port 8000 (docs at /docs).

Read-only. Forecasts are published with publication lag, so the monitor is an early warning
based on the latest released customs data, not a live feed.

Errors: 404 unknown series/origin, 422 invalid input, 503 a required model or data artifact is missing
(the body names the file and the stage that produces it). /live answers without touching any data.
"""
import logging
import time
from typing import Optional

from fastapi import FastAPI, HTTPException, Path, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from src.monitor import service as svc

log = logging.getLogger("monitor.api")
app = FastAPI(title="Fuel Import Risk Monitor", version="1.1",
              description="Probabilistic forecasts of monthly refined-fuel imports and an import-shortfall signal "
                          "for landlocked economies. The p_shortfall fields are the import-shortfall signal probability "
                          "(imports below 75% of the seasonal baseline), not a probability of physical shortage; domestic "
                          "production, stocks and FX are not observed. Research prototype; data: UN Comtrade and public sources.")

ISO3 = Path(..., pattern="^[A-Za-z]{3}$", description="ISO3 country code, e.g. KGZ")
PRODUCT = Path(..., pattern="^(gasoline|distillates)$")
ORIGIN = Query("latest", pattern=r"^(latest|\d{4}-\d{2})$", description="forecast origin month, YYYY-MM")


# ---------------------------------------------------------------- response schemas
class Health(BaseModel):
    status: str
    latest_origin: str
    model: str
    dataset_version: Optional[str] = None
    snapshot_id: Optional[str] = None
    rules_version: Optional[str] = None
    synthetic: bool = False


class SeriesItem(BaseModel):
    iso3: str
    country: str
    product: str
    tier: str
    evaluated: bool
    importer_type: Optional[str] = None


class RiskRow(BaseModel):
    iso3: str
    product: str
    p_shortfall: Optional[float] = None
    status: str
    p_shortfall_raw: Optional[float] = None
    recalibrated: bool
    p_shortfall_70: Optional[float] = None
    p_shortfall_80: Optional[float] = None
    median_t: Optional[float] = None
    low80_t: Optional[float] = None
    high80_t: Optional[float] = None
    baseline_t: Optional[float] = None
    hhi_12m: Optional[float] = None
    largest_supplier_share: Optional[float] = None
    months_since_data: Optional[int] = None
    conformal: bool


class Risk(BaseModel):
    origin: str
    model: str
    rows: list[RiskRow]


class HistoryPoint(BaseModel):
    month: str
    mass_t: Optional[float] = None
    public_at_origin: bool


class ForecastPoint(BaseModel):
    task: str
    label: str
    target_month: str
    q025_t: Optional[float] = None
    q100_t: Optional[float] = None
    q500_t: Optional[float] = None
    q900_t: Optional[float] = None
    q975_t: Optional[float] = None
    p_shortfall: Optional[float] = None


class Forecast(BaseModel):
    series_id: str
    origin: str
    model: str
    history: list[HistoryPoint]
    forecasts: list[ForecastPoint]


class Supplier(BaseModel):
    iso3: Optional[str] = None
    name: Optional[str] = None
    mass_t: float
    share: float


class Suppliers(BaseModel):
    iso3: str
    product: str
    window: str
    suppliers: list[Supplier]


class Event(BaseModel):
    event_id: str
    title: str
    role: Optional[str] = None
    type: Optional[str] = None
    start: Optional[str] = None
    end: Optional[str] = None
    announced: Optional[str] = None
    scope: Optional[str] = None
    confidence: Optional[str] = None
    source: Optional[str] = None


# ---------------------------------------------------------------- errors and logging
@app.exception_handler(svc.ArtifactMissing)
async def artifact_missing(request: Request, exc: svc.ArtifactMissing):
    log.error("%s %s: %s", request.method, request.url.path, exc)
    return JSONResponse(status_code=503, content={"detail": str(exc), "missing": exc.missing,
                                                  "hint": "build or restore the artifacts listed; see docs/reproducibility.md"})


@app.exception_handler(Exception)
async def unexpected(request: Request, exc: Exception):
    log.exception("%s %s failed", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": f"internal error ({type(exc).__name__}); see the API log"})


@app.middleware("http")
async def access_log(request: Request, call_next):
    t0 = time.perf_counter()
    response = await call_next(request)
    log.info("%s %s %d %.0fms", request.method, request.url.path, response.status_code, 1000 * (time.perf_counter() - t0))
    return response


def _call(fn, *args):
    try:
        return fn(*args)
    except svc.NotFound as e:
        raise HTTPException(status_code=404, detail=str(e.args[0])) from None
    except svc.InvalidInput as e:
        raise HTTPException(status_code=422, detail=str(e)) from None


# ---------------------------------------------------------------- endpoints
@app.get("/live", summary="Liveness: the process answers; touches no data")
def live():
    return {"status": "alive"}


@app.get("/health", response_model=Health, responses={503: {"description": "required artifacts missing"}},
         summary="Readiness: all monitor inputs are present and the latest forecast origin")
def health():
    missing = svc.missing_artifacts()
    if missing:
        raise svc.ArtifactMissing(missing)
    o = svc.latest_origin()
    return {"status": "ok", "latest_origin": f"{o:%Y-%m}", "model": svc.settings()["monitor"]["model"],
            "rules_version": svc.settings()["modeling"]["rules_version"], **svc.dataset_version()}


@app.get("/series", response_model=list[SeriesItem])
def series():
    return svc.series_list()


@app.get("/risk", response_model=Risk, summary="Import-shortfall signal for every series at one origin")
def risk(origin: str = ORIGIN):
    return _call(svc.risk_table, origin)


@app.get("/forecast/{iso3}/{product}", response_model=Forecast)
def forecast(iso3: str = ISO3, product: str = PRODUCT, origin: str = ORIGIN):
    return _call(svc.forecast, iso3, product, origin)


@app.get("/suppliers/{iso3}/{product}", response_model=Suppliers, summary="Supplier mix (mass shares) over the last months")
def suppliers(iso3: str = ISO3, product: str = PRODUCT, months: int = Query(12, ge=1, le=60)):
    return _call(svc.suppliers, iso3, product, months)


@app.get("/events/{iso3}", response_model=list[Event], summary="Documented shock events from the sourced calendar")
def events(iso3: str = ISO3):
    return svc.events(iso3)


@app.get("/performance", summary="Backtest accuracy table (reports/phase3/tables/accuracy.csv)")
def performance():
    return _call(svc.performance)
