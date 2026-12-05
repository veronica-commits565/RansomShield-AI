def monitoring_agent(events):
    return [{**e, "event_type": e.get("event_type", e.get("event", "unknown")),
             "path": e.get("path", e.get("file", ""))} for e in events]
