from __future__ import annotations
from collections import defaultdict
from typing import Any

def validate_records(records: list[dict[str,Any]]) -> list[str]:
    if not isinstance(records,list): return ["records must be a list"]
    return [f"record[{i}] must be an object" for i,r in enumerate(records) if not isinstance(r,dict)]
def analyze(records: list[dict[str,Any]], watermark_minutes: int=15) -> dict[str,Any]:
    if watermark_minutes<0: raise ValueError("watermark_minutes cannot be negative")
    latest={}; late=[]; malformed=[]
    for r in records:
        if not isinstance(r,dict) or not r.get("event_id") or not r.get("event_time"):
            malformed.append(r); continue
        event_time=str(r["event_time"])
        if r.get("is_late") or int(r.get("lateness_minutes",0))>watermark_minutes: late.append(r); continue
        latest[r["event_id"]]=r
    counts=defaultdict(int)
    for r in latest.values(): counts[str(r.get("event_type","unknown"))]+=1
    return {"current_events":list(latest.values()),"late_events":late,"malformed_events":malformed,"counts_by_type":dict(sorted(counts.items()))}

