import pytest

from gcp_real_time_data_lakehouse import core


def test_latest_event_version_wins_independent_of_input_order():
    rows = [
        {"event_id": "e1", "event_time": "2026-01-01T12:00:00Z", "event_type": "view"},
        {"event_id": "e1", "event_time": "2026-01-01T13:00:00Z", "event_type": "purchase"},
    ]
    result = core.analyze(list(reversed(rows)))
    assert result["current_events"][0]["event_type"] == "purchase"
    assert result["counts_by_type"] == {"purchase": 1}


def test_events_beyond_watermark_are_separated():
    rows = [
        {"event_id": "e1", "event_time": "2026-01-01T12:00:00Z", "lateness_minutes": 20},
        {"event_id": "e2", "event_time": "2026-01-01T12:00:00Z", "lateness_minutes": 5},
    ]
    result = core.analyze(rows, watermark_minutes=15)
    assert len(result["late_events"]) == 1
    assert result["current_events"][0]["event_id"] == "e2"


def test_invalid_timestamps_and_lateness_are_rejected():
    assert core.validate_records([{"event_id": "e1", "event_time": "yesterday"}])
    assert core.validate_records([{"event_id": "e1", "event_time": "2026-01-01T00:00:00Z", "lateness_minutes": -1}])


def test_watermark_must_be_non_negative_integer():
    with pytest.raises(ValueError):
        core.analyze([], watermark_minutes=-1)
    with pytest.raises(ValueError):
        core.analyze([], watermark_minutes=1.5)


def test_empty_input():
    assert core.analyze([])["current_events"] == []
