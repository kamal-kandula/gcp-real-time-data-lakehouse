from gcp_real_time_data_lakehouse.storage import write_events_to_gcs


class FakeBlob:
    def __init__(self, name): self.name, self.body, self.content_type = name, None, None
    def upload_from_string(self, body, content_type): self.body, self.content_type = body, content_type


class FakeBucket:
    def __init__(self): self.blobs = []
    def blob(self, name):
        blob = FakeBlob(name); self.blobs.append(blob); return blob


class FakeStorage:
    def __init__(self): self.target = FakeBucket()
    def bucket(self, name): return self.target


def test_gcs_writer_writes_deterministic_partitioned_jsonl():
    client = FakeStorage()
    result = write_events_to_gcs([
        {"event_id":"e1","event_time":"2026-12-01T10:00:00Z"},
        {"event_id":"e2","event_time":"2026-12-01T11:00:00Z"},
    ], "demo-bucket", client=client)
    assert result["record_count"] == 2
    assert len(client.target.blobs) == 1
    assert "event_date=2026-12-01" in client.target.blobs[0].name
    assert client.target.blobs[0].content_type == "application/x-ndjson"


def test_naive_event_timestamps_are_treated_as_utc():
    client = FakeStorage()
    result = write_events_to_gcs(
        [{"event_id": "naive", "event_time": "2026-12-01T23:30:00"}],
        "demo-bucket",
        client=client,
    )
    assert "event_date=2026-12-01" in result["objects_written"][0]["name"]
