from collections import Counter


class EventProcessor:
    def process_event(self, event):
        event_type = event.get("event_type", event.get("event", "unknown"))
        return {"event": event, "event_type": event_type,
                "suspicious": event_type == "renamed",
                "reason": "File rename requires review" if event_type == "renamed" else "Routine file activity"}

    def analyse_activity(self, events=None):
        items = events if events is not None else getattr(self, "processed_events", [])
        counts = Counter(e.get("event_type", e.get("event", "unknown")) for e in items)
        total = len(items)
        renamed, modified, deleted = counts.get("renamed", 0), counts.get("modified", 0), counts.get("deleted", 0)
        return {"total_events": total, "modified_files": modified, "renamed_files": renamed,
                "deleted_files": deleted, "suspicious_activity": renamed >= 5 or (modified >= 25 and total >= 35)}

    def process_events(self, events):
        return self.analyse_activity(events)


def process_events(events):
    return EventProcessor().process_events(events)
