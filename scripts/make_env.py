"""Tworzy .env z .env.example z losowym hasłem bazy (uruchamiane przez `make up`, gdy .env nie istnieje)."""
from __future__ import annotations

import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    target = ROOT / ".env"
    if target.exists():
        return
    lines = (ROOT / ".env.example").read_text(encoding="utf-8").splitlines()
    out = [f"POSTGRES_PASSWORD={secrets.token_hex(16)}" if line.startswith("POSTGRES_PASSWORD=") else line
           for line in lines]
    target.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("utworzono .env z losowym hasłem bazy")


if __name__ == "__main__":
    main()
