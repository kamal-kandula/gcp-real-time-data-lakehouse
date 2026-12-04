"""Google Cloud Storage writer for validated event JSONL."""
from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from typing import Any
from .core import validate_records


def write_events_to_gcs(records: list[dict[str, Any]], bucket_name: str, prefix: str = "raw/events", client=None) -> dict[str, Any]:
    errors = validate_records(records)
    if errors:
        raise ValueError("; ".join(errors))
    if not isinstance(bucket_name, str) or not bucket_name.strip():
        raise ValueError("bucket_name is required")
    if client is None:
        try:
            from google.cloud import storage
        except ImportError as exc:
            raise RuntimeError("GCS publishing requires: pip install -e '.[gcp]'") from exc
        client = storage.Client()
    bucket = client.bucket(bucket_name)
    partitions: dict[str, list[dict[str, Any]]] = {}
    for row in records:
        timestamp = datetime.fromisoformat(row["event_time"].replace("Z", "+00:00"))
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)
        day = timestamp.astimezone(timezone.utc).date().isoformat()
        partitions.setdefault(day, []).append(row)
    written = []
    for day, rows in sorted(partitions.items()):
        body = "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows)
        digest = hashlib.sha256(body.encode()).hexdigest()
        name = f"{prefix.strip('/')}/event_date={day}/events-{digest[:16]}.jsonl"
        blob = bucket.blob(name)
        blob.upload_from_string(body, content_type="application/x-ndjson")
        written.append({"bucket": bucket_name, "name": name, "records": len(rows), "sha256": digest})
    return {"objects_written": written, "record_count": len(records)}
