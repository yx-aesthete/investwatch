"""Harmonogram: co INTERVAL_MINUTES zleca ponowne pobranie listy obserwowanych źródeł (okresowa aktualizacja)."""
from __future__ import annotations

import logging
import os
import time
from pathlib import Path

from redis import Redis
from rq import Queue

RESULT_TTL = 7 * 24 * 3600  # jak w api: statystyki kolektora z ostatnich 7 dni

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s scheduler %(message)s")
WATCHLIST = Path(os.environ.get("WATCHLIST", "/samples/watchlist.txt"))
INTERVAL = int(os.environ.get("INTERVAL_MINUTES", "30")) * 60


def run_once(queue: Queue) -> int:
    lines = [l.split() for l in WATCHLIST.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    for parts in lines:
        queue.enqueue("jobs.collect", parts[0], parts[1] if len(parts) > 1 else "www", job_timeout=180,
                      result_ttl=RESULT_TTL, failure_ttl=RESULT_TTL)
    logging.info("zlecono %d źródeł", len(lines))
    return len(lines)


def main() -> None:
    queue = Queue("collect", connection=Redis.from_url(os.environ.get("REDIS_URL", "redis://redis:6379/0")))
    while True:
        try:
            run_once(queue)
        except (OSError, ConnectionError) as exc:
            logging.error("błąd harmonogramu: %s", exc)
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
