"""Warstwa składowania: Postgres (metadane i wyniki) przez psycopg 3."""
from __future__ import annotations

import os
from contextlib import contextmanager

from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from psycopg_pool import ConnectionPool

SCHEMA = """
CREATE TABLE IF NOT EXISTS records (
    id            BIGSERIAL PRIMARY KEY,
    url           TEXT NOT NULL,
    source        TEXT NOT NULL DEFAULT 'www',
    title         TEXT NOT NULL DEFAULT '',
    author        TEXT NOT NULL DEFAULT '',
    module        TEXT NOT NULL,
    score         REAL NOT NULL,
    status        TEXT NOT NULL DEFAULT 'nowy',
    content_hash  TEXT NOT NULL,
    object_key    TEXT,
    entity        JSONB,
    proportion    JSONB,
    checklist     JSONB NOT NULL,
    modules       JSONB NOT NULL,
    text          TEXT NOT NULL,
    collected_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (url, content_hash)
);
ALTER TABLE records ADD COLUMN IF NOT EXISTS published_at TIMESTAMPTZ;
ALTER TABLE records ADD COLUMN IF NOT EXISTS signals JSONB;
ALTER TABLE records ADD COLUMN IF NOT EXISTS duplicate_of JSONB;
CREATE INDEX IF NOT EXISTS records_collected_idx ON records (collected_at DESC);
CREATE INDEX IF NOT EXISTS records_module_idx ON records (module);
"""

_pool: ConnectionPool | None = None


def pool() -> ConnectionPool:
    global _pool
    if _pool is None:
        _pool = ConnectionPool(os.environ["DATABASE_URL"], min_size=1, max_size=5, kwargs={"row_factory": dict_row})
    return _pool


@contextmanager
def conn():
    with pool().connection() as c:
        yield c


def init() -> None:
    with conn() as c:
        c.execute(SCHEMA)


LIST_COLUMNS = ("id, url, source, title, author, module, score, status, entity, proportion, collected_at, duplicate_of, "
                "published_at, COALESCE(published_at, collected_at) AS seen_at")


def insert_record(r: dict) -> dict | None:
    """Zapisuje rekord; duplikat (ten sam URL i ta sama treść) zwraca None."""
    with conn() as c:
        row = c.execute(
            f"""INSERT INTO records (url, source, title, author, module, score, content_hash, object_key,
                                     entity, proportion, checklist, modules, text, published_at, signals, duplicate_of)
                VALUES (%(url)s, %(source)s, %(title)s, %(author)s, %(module)s, %(score)s, %(content_hash)s,
                        %(object_key)s, %(entity)s, %(proportion)s, %(checklist)s, %(modules)s, %(text)s, %(published_at)s, %(signals)s, %(duplicate_of)s)
                ON CONFLICT (url, content_hash) DO NOTHING
                RETURNING {LIST_COLUMNS}""",
            {**r, "entity": Jsonb(r.get("entity")), "proportion": Jsonb(r.get("proportion")),
             "checklist": Jsonb(r["checklist"]), "modules": Jsonb(r["modules"]), "object_key": r.get("object_key"),
             "published_at": r.get("published_at"), "signals": Jsonb(r.get("signals")),
             "duplicate_of": Jsonb(r.get("duplicate_of"))},
        ).fetchone()
    return row


def list_records(filters: dict) -> list[dict]:
    where, params = [], {}
    for key in ("module", "source", "status"):
        if filters.get(key):
            where.append(f"{key} = %({key})s")
            params[key] = filters[key]
    if filters.get("date_from"):
        where.append("COALESCE(published_at, collected_at) >= %(date_from)s")
        params["date_from"] = filters["date_from"]
    if filters.get("date_to"):
        where.append("COALESCE(published_at, collected_at) < (%(date_to)s::date + 1)")
        params["date_to"] = filters["date_to"]
    sql = f"SELECT {LIST_COLUMNS} FROM records"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY COALESCE(published_at, collected_at) DESC LIMIT 500"
    with conn() as c:
        return c.execute(sql, params).fetchall()


def get_record(record_id: int) -> dict | None:
    with conn() as c:
        return c.execute("SELECT * FROM records WHERE id = %s", (record_id,)).fetchone()


def set_status(record_id: int, status: str) -> dict | None:
    with conn() as c:
        return c.execute(
            "UPDATE records SET status = %s WHERE id = %s RETURNING id, status", (status, record_id)
        ).fetchone()


def scores_by_url() -> dict[str, float]:
    """Najnowszy wynik dla każdego URL (do kalibracji na zbiorze etykietowanym)."""
    with conn() as c:
        rows = c.execute(
            "SELECT DISTINCT ON (url) url, score FROM records ORDER BY url, collected_at DESC"
        ).fetchall()
    return {r["url"]: float(r["score"]) for r in rows}


def daily_scores(days: int) -> list[dict]:
    with conn() as c:
        return c.execute(
            "SELECT COALESCE(published_at, collected_at)::date AS day, score FROM records "
            "WHERE COALESCE(published_at, collected_at) >= now() - make_interval(days => %s)",
            (days,),
        ).fetchall()


def campaign_candidates(days: int, limit: int = 500) -> list[dict]:
    """Materiały z treścią i sygnałami z ostatnich dni (wejście do wykrywania kampanii)."""
    with conn() as c:
        return c.execute(
            "SELECT id, url, author, source, title, text, entity, signals, score, "
            "COALESCE(published_at, collected_at) AS seen_at FROM records "
            "WHERE COALESCE(published_at, collected_at) >= now() - make_interval(days => %s) "
            "ORDER BY COALESCE(published_at, collected_at) DESC LIMIT %s",
            (days, limit),
        ).fetchall()


def find_by_url(url: str) -> dict | None:
    with conn() as c:
        return c.execute(f"SELECT {LIST_COLUMNS} FROM records WHERE url = %s ORDER BY collected_at DESC LIMIT 1",
                         (url,)).fetchone()


def similar_length_texts(length: int, limit: int = 200) -> list[dict]:
    """Ostatnie materiały o podobnej długości (0,8–1,25×): tylko takie mogą mieć podobieństwo >= 0,8."""
    with conn() as c:
        return c.execute(
            "SELECT id, text FROM records WHERE length(text) BETWEEN %s AND %s ORDER BY collected_at DESC LIMIT %s",
            (int(length * 0.8), int(length * 1.25) + 1, limit),
        ).fetchall()
