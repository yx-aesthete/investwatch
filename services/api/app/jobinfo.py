"""Czytelne informacje o zadaniach kolejki (błędy i czas) dla statystyk kolektora."""
from __future__ import annotations

import re

_EXC_LINE = re.compile(r"^([\w.]+(?:Error|Exception|Unavailable|Timeout)): (.+)$")


def job_time(job) -> float:
    """Chwila zakończenia (albo zlecenia) zadania jako znacznik czasu; bez mieszania stref czasowych."""
    moment = job.ended_at or job.enqueued_at
    return moment.timestamp() if moment else 0.0


def error_message(exc_string: str) -> str:
    """Ostatnia linia wyjątku bez nazwy klasy (np. „Client error '400 Bad Request' …”), nie link pomocy."""
    lines = [line.strip() for line in exc_string.strip().splitlines() if line.strip()]
    for line in reversed(lines):
        match = _EXC_LINE.match(line)
        if match:
            return match.group(2)
    return lines[-1] if lines else ""
