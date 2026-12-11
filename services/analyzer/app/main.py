"""Serwis analyzer: HTTP API silnika analitycznego (preprocessing + moduły M1–M3)."""
from __future__ import annotations

import logging

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .modules import analyze
from .preprocess import content_hash, normalize, strip_html
from .registry import load as load_registry

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s analyzer %(message)s")
app = FastAPI(title="InvestWatch analyzer", version="0.1.0")


class AnalyzeIn(BaseModel):
    text: str = Field(default="", max_length=200_000)
    html: str = Field(default="", max_length=2_000_000)
    author: str = Field(default="", max_length=300)
    url: str = Field(default="", max_length=2000)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/registry")
def registry_stats() -> dict:
    """Ile podmiotów zna analizator i skąd: lista ostrzeżeń KNF z importu i dane demonstracyjne."""
    data = load_registry()
    warnings = data["lista_ostrzezen"]
    return {"warnings_knf": sum(1 for e in warnings if e.get("source") == "KNF"),
            "warnings_demo": sum(1 for e in warnings if e.get("source") != "KNF"),
            "register_demo": len(data["firmy_inwestycyjne"]), "knf_fetched_at": data.get("_knf_pobrano")}


@app.post("/analyze")
def analyze_endpoint(body: AnalyzeIn) -> dict:
    text = normalize(strip_html(body.html) if body.html else body.text)
    result = analyze(text, author=body.author, url=body.url)
    logging.info("analiza url=%s modul=%s wynik=%.2f", body.url or "-", result["module"], result["score"])
    return {**result, "text": text, "content_hash": content_hash(text)}
