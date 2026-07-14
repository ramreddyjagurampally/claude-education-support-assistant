from __future__ import annotations

import csv
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def query_id(query: str) -> str:
    return hashlib.sha256(query.encode("utf-8")).hexdigest()[:12]


def append_csv(filename: str, row: dict[str, Any]) -> None:
    path = Path("data") / filename
    path.parent.mkdir(exist_ok=True)
    exists = path.exists()
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(row))
        if not exists:
            writer.writeheader()
        writer.writerow({"timestamp_utc": datetime.now(timezone.utc).isoformat(), **row})
