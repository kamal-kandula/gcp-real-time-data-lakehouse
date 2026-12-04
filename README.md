# GCP Real-Time Data Lakehouse

A watermark-aware event processing core with an optional, working Google Cloud Storage landing-zone writer.

## Implemented

- Parse and normalize ISO-8601 event timestamps to UTC.
- Separate late events using a configurable lateness threshold.
- Deduplicate event IDs by retaining the latest accepted event.
- Aggregate accepted events by event type.
- Write validated event JSONL to GCS with UTC date partitions and deterministic content-hash object names.
- Unit-test the GCS adapter with a mocked storage client.
- Expose the local event-analysis core through FastAPI.

This repository does not claim that Pub/Sub, Dataflow, BigQuery, Dataproc, or Composer resources have been deployed. GCS writing is implemented; a configured GCP project and credentials are required for live cloud execution.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev,gcp]"
pytest -q
```

Configure Application Default Credentials, for example with gcloud auth application-default login.

## Upload validated events

```python
from gcp_real_time_data_lakehouse.storage import write_events_to_gcs

result = write_events_to_gcs(
    records=[
        {"event_id": "e-1", "event_time": "2026-12-01T10:00:00Z", "event_type": "order"}
    ],
    bucket_name="YOUR_BUCKET",
    prefix="raw/events",
)
print(result)
```

Objects are written under event_date=YYYY-MM-DD/ and include a SHA-256 digest in the object name.

## Run the API

```bash
uvicorn gcp_real_time_data_lakehouse.api:app --reload
```

Open http://127.0.0.1:8000/docs.

## Scope

The GCS writer is a batch landing-zone adapter. The Python watermark implementation is not a distributed streaming state store. Production use still requires IAM, encryption, schema evolution, monitoring, orchestration, and a configured downstream analytics engine.

## License

MIT