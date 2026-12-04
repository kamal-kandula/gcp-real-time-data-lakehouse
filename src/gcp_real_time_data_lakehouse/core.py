"""Watermark-aware event deduplication and event-type aggregation."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def _timestamp(value: Any) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("event_time must be non-empty ISO-8601 text")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("event_time must be valid ISO-8601") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def validate_records(records: Any) -> list[str]:
    if not isinstance(records, list):
        return ["records must be a list"]
    errors: list[str] = []
    for index, row in enumerate(records):
        if not isinstance(row, dict):
            errors.append(f"record[{index}] must be an object")
            continue
        if not isinstance(row.get("event_id"), str) or not row["event_id"].strip():
            errors.append(f"record[{index}].event_id must be non-empty text")
        try:
            _timestamp(row.get("event_time"))
        except ValueError as exc:
            errors.append(f"record[{index}].{exc}")
        try:
            lateness = int(row.get("lateness_minutes", 0))
        except (TypeError, ValueError):
            errors.append(f"record[{index}].lateness_minutes must be an integer")
            continue
        if lateness < 0:
            errors.append(f"record[{index}].lateness_minutes must be non-negative")
        if "is_late" in row and not isinstance(row["is_late"], bool):
            errors.append(f"record[{index}].is_late must be boolean")
    return errors


def analyze(records: list[dict[str, Any]], watermark_minutes: int = 15) -> dict[str, Any]:
    errors = validate_records(records)
    if errors:
        raise ValueError("; ".join(errors))
    if not isinstance(watermark_minutes, int) or isinstance(watermark_minutes, bool) or watermark_minutes < 0:
        raise ValueError("watermark_minutes must be a non-negative integer")

    latest: dict[str, tuple[datetime, dict[str, Any]]] = {}
    late = []
    for row in records:
        event_time = _timestamp(row["event_time"])
        if row.get("is_late", False) or int(row.get("lateness_minutes", 0)) > watermark_minutes:
            late.append(row)
            continue
        event_id = row["event_id"]
        previous = latest.get(event_id)
        if previous is None or event_time > previous[0]:
            latest[event_id] = (event_time, row)

    current_events = [value[1] for _, value in sorted(latest.items())]
    counts: dict[str, int] = {}
    for row in current_events:
        event_type = str(row.get("event_type", "unknown"))
        counts[event_type] = counts.get(event_type, 0) + 1
    return {
        "current_events": current_events,
        "late_events": late,
        "malformed_events": [],
        "counts_by_type": dict(sorted(counts.items())),
    }
