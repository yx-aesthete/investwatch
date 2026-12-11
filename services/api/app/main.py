"""Serwis api: REST dla dashboardu, zapis wyników, alerty Socket.io."""
from __future__ import annotations

import hashlib
import json
import logging
import os
import time
from collections import defaultdict
from contextlib import asynccontextmanager
from datetime import date, datetime
from typing import Literal, Optional

import httpx
import socketio
from starlette.concurrency import run_in_threadpool
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from redis import Redis
from rq import Queue

from . import db
from .calibration import report, risk_level
from .campaigns import find_campaigns, near_duplicate
from .jobinfo import error_message as _error_message, job_time as _job_time

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s api %(message)s")
log = logging.getLogger("api")

ANALYZER_URL = os.environ.get("ANALYZER_URL", "http://analyzer:8001")
ALERT_THRESHOLD = float(os.environ.get("ALERT_THRESHOLD", "0.7"))
LABELS_PATH = os.environ.get("LABELS_PATH", "/samples/labels.json")
RESULT_TTL = 7 * 24 * 3600  # rejestry zakończonych i nieudanych zadań trzymamy tyle samo (statystyki kolektora)
STATUSES = ("nowy", "w analizie", "potwierdzony", "odrzucony")
SOURCES = ("www", "facebook", "instagram", "tiktok", "youtube", "tekst")

@asynccontextmanager
async def lifespan(_app: FastAPI):
    db.init()
    log.info("schemat bazy gotowy")
    yield


# None = tylko to samo pochodzenie (z uwzględnieniem X-Forwarded-Proto/Host za tunelem HTTPS).
# Pusta lista wyłączałaby kontrolę i wpuszczała połączenia z dowolnej domeny.
sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins=None)
api = FastAPI(title="InvestWatch api", version="0.1.0", lifespan=lifespan)
app = socketio.ASGIApp(sio, other_asgi_app=api)


def _with_level(row: dict, threshold: float) -> dict:
    return {**row, "risk_level": risk_level(float(row["score"]), threshold)}


def _public(row: dict) -> dict:
    out = {k: v for k, v in row.items() if k != "text"}
    for key in ("collected_at", "published_at", "seen_at"):
        if hasattr(out.get(key), "isoformat"):
            out[key] = out[key].isoformat()
    return out


async def _publish(row: dict) -> None:
    payload = _public(_with_level(row, 0.5))
    await sio.emit("record:new", payload)
    if float(row["score"]) >= ALERT_THRESHOLD:
        await sio.emit("alert:high", payload)
        log.info("alert wysokiego ryzyka id=%s wynik=%.2f", row["id"], row["score"])


class RecordIn(BaseModel):
    url: str
    source: str = "www"
    title: str = ""
    author: str = ""
    module: str
    score: float
    content_hash: str
    object_key: Optional[str] = None
    entity: Optional[dict] = None
    proportion: Optional[dict] = None
    checklist: list
    modules: dict
    text: str
    published_at: Optional[datetime] = None
    signals: Optional[dict] = None


def _insert_with_duplicate_check(record: dict) -> dict | None:
    """Zapis z oznaczeniem prawie duplikatu (poza pętlą zdarzeń: tokenizacja kandydatów kosztuje)."""
    text = record["text"]
    return db.insert_record({**record, "duplicate_of": near_duplicate(text, db.similar_length_texts(len(text)))})


@api.post("/internal/records")
async def internal_records(body: RecordIn) -> dict:
    record = body.model_dump()
    row = await run_in_threadpool(_insert_with_duplicate_check, record)
    if row is None:
        return {"duplicate": True}
    await _publish(row)
    return {"id": row["id"]}


@api.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@api.get("/api/records")
def records(
    module: Optional[str] = None, source: Optional[str] = None, status: Optional[str] = None,
    risk: Optional[str] = None, date_from: Optional[date] = Query(None, alias="from"),
    date_to: Optional[date] = Query(None, alias="to"), threshold: float = Query(0.5, ge=0, le=1),
) -> list[dict]:
    rows = db.list_records({"module": module, "source": source, "status": status,
                            "date_from": date_from, "date_to": date_to})
    out = [_public(_with_level(r, threshold)) for r in rows]
    return [r for r in out if not risk or r["risk_level"] == risk]


@api.get("/api/records/{record_id}")
def record(record_id: int, threshold: float = Query(0.5, ge=0, le=1)) -> dict:
    row = db.get_record(record_id)
    if not row:
        raise HTTPException(404, "Nie ma takiego rekordu")
    out = _with_level(row, threshold)
    for key in ("collected_at", "published_at"):
        if hasattr(out.get(key), "isoformat"):
            out[key] = out[key].isoformat()
    return out


class StatusIn(BaseModel):
    status: Literal["nowy", "w analizie", "potwierdzony", "odrzucony"]


@api.patch("/api/records/{record_id}")
async def update_status(record_id: int, body: StatusIn) -> dict:
    row = db.set_status(record_id, body.status)
    if not row:
        raise HTTPException(404, "Nie ma takiego rekordu")
    await sio.emit("record:updated", row)
    return row


def _queue() -> Queue:
    return Queue("collect", connection=Redis.from_url(os.environ.get("REDIS_URL", "redis://redis:6379/0")))


@api.get("/api/stats/registry")
async def registry_stats() -> dict:
    """Stan rejestru w analizatorze (liczba podmiotów z listy ostrzeżeń KNF i data importu)."""
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(f"{ANALYZER_URL}/registry")
        resp.raise_for_status()
    except httpx.HTTPError as exc:
        log.warning("analizator niedostępny przy statystykach rejestru: %s", exc)
        raise HTTPException(502, "Analizator jest niedostępny, nie da się odczytać stanu rejestru") from exc
    return resp.json()


@api.get("/api/stats/collector")
def collector_stats() -> dict:
    """Skuteczność zbierania: zadania w kolejce, zakończone i nieudane (z przyczyną ostatnich błędów)."""
    queue = _queue()
    failed_ids = queue.failed_job_registry.get_job_ids()
    jobs = [j for j in queue.job_class.fetch_many(failed_ids[-50:], connection=queue.connection) if j is not None]
    jobs.sort(key=_job_time, reverse=True)  # najnowsze błędy pierwsze
    failures = []
    for job in jobs[:5]:
        reason = (job.latest_result().exc_string if job.latest_result() else "") or ""
        failures.append({"url": job.args[0] if job.args else "", "error": _error_message(reason)})
    done, failed = len(queue.finished_job_registry), len(failed_ids)
    return {"queued": len(queue), "started": len(queue.started_job_registry), "finished": done,
            "failed": failed, "success_rate": round(done / (done + failed), 3) if done + failed else None,
            "recent_failures": failures}


class CollectIn(BaseModel):
    url: str = Field(pattern=r"^https?://", max_length=2000)
    source: Literal["www", "facebook", "instagram", "tiktok", "youtube"] = "www"


@api.post("/api/collect")
def collect(body: CollectIn) -> dict:
    job = _queue().enqueue("jobs.collect", body.url, body.source, job_timeout=180,
                           result_ttl=RESULT_TTL, failure_ttl=RESULT_TTL)
    log.info("zlecono pobranie url=%s zadanie=%s", body.url, job.id)
    return {"job_id": job.id}


class TextIn(BaseModel):
    text: str = Field(min_length=20, max_length=200_000)
    author: str = Field(default="", max_length=300)
    source: Literal["www", "facebook", "instagram", "tiktok", "youtube", "tekst"] = "tekst"


@api.post("/api/analyze-text")
async def analyze_text(body: TextIn) -> dict:
    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(f"{ANALYZER_URL}/analyze", json={"text": body.text, "author": body.author})
    resp.raise_for_status()
    result = resp.json()
    digest = hashlib.sha256(body.text.encode("utf-8")).hexdigest()[:16]
    row = await run_in_threadpool(_insert_with_duplicate_check, {
        **{k: result[k] for k in ("module", "score", "content_hash", "entity", "proportion", "checklist", "modules", "text")},
        "url": f"tekst://{digest}", "source": body.source, "title": body.text[:80], "author": body.author,
    })
    if row is None:  # ta sama treść była już analizowana: zwracamy istniejącą sprawę zamiast błędu
        existing = db.find_by_url(f"tekst://{digest}")
        if existing is None:
            raise HTTPException(409, "Ta treść była już analizowana")
        return {**_public(_with_level(existing, 0.5)), "duplicate": True}
    await _publish(row)
    return _public(_with_level(row, 0.5))


@api.get("/api/stats/trend")
def trend(days: int = Query(14, ge=1, le=365), threshold: float = Query(0.5, ge=0, le=1)) -> list[dict]:
    buckets: dict = defaultdict(lambda: {"wysokie": 0, "średnie": 0, "niskie": 0})
    for row in db.daily_scores(days):
        buckets[row["day"].isoformat()][risk_level(float(row["score"]), threshold)] += 1
    return [{"date": d, **v} for d, v in sorted(buckets.items())]


_CAMPAIGN_CACHE: dict[int, tuple[float, list[dict]]] = {}
CAMPAIGN_CACHE_S = 20.0


def _campaigns_cached(days: int) -> list[dict]:
    """Wynik zależy tylko od okna dni; próg liczymy po wykryciu, więc suwak nie przelicza grafu."""
    hit = _CAMPAIGN_CACHE.get(days)
    if hit and time.monotonic() - hit[0] < CAMPAIGN_CACHE_S:
        return hit[1]
    rows = [{**r, "seen_at": r["seen_at"].isoformat() if hasattr(r.get("seen_at"), "isoformat") else r.get("seen_at")}
            for r in db.campaign_candidates(days)]
    found = find_campaigns(rows)
    _CAMPAIGN_CACHE[days] = (time.monotonic(), found)
    return found


@api.get("/api/campaigns")
def campaigns(days: int = Query(90, ge=1, le=365), threshold: float = Query(0.5, ge=0, le=1)) -> list[dict]:
    """Kampanie: ten sam scenariusz, link partnerski lub podmiot u wielu autorów (ADR-006)."""
    found = _campaigns_cached(days)
    return [{**c, "risk_level": risk_level(c["max_score"], threshold)} for c in found]


DATASETS = {"uczacy": "labels.json", "deweloperski": "holdout/labels.json", "testowy": "test2/labels.json"}


def _labels(dataset: Optional[str] = None) -> dict:
    """Etykiety ze zbiorów (ADR-005); bez wskazania zbioru: uczący i deweloperski (ślepy testowy tylko jawnie)."""
    base = os.path.dirname(LABELS_PATH)
    out: dict = {}
    for name, rel in DATASETS.items():
        if (dataset and name != dataset) or (not dataset and name == "testowy"):
            continue
        try:
            with open(os.path.join(base, rel), encoding="utf-8") as fh:
                out.update(json.load(fh))
        except FileNotFoundError:
            continue
    return out


@api.get("/api/calibration")
def calibration(threshold: float = Query(0.5, ge=0, le=1), module: Optional[str] = None,
                dataset: Optional[Literal["uczacy", "deweloperski", "testowy"]] = None) -> dict:
    labels = _labels(dataset)
    scores = db.scores_by_url()
    pairs = [(scores[url], bool(lab["violation"])) for url, lab in labels.items()
             if url in scores and (not module or lab.get("module") == module)]
    return report(pairs, threshold)
