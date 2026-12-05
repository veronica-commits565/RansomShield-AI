from collections import Counter
from datetime import datetime, timezone

class FeatureExtractor:
    def extract_features(self, events):
        counts = Counter(e.get("event_type", e.get("event", "unknown")) for e in events)
        total = len(events)
        parsed = []
        for event in events:
            try:
                stamp = datetime.fromisoformat(str(event.get("timestamp", "")).replace("Z", "+00:00"))
                if stamp.tzinfo is None: stamp = stamp.replace(tzinfo=timezone.utc)
                parsed.append((stamp, event))
            except (ValueError, TypeError):
                continue
        reference = max((stamp for stamp, _ in parsed), default=datetime.now(timezone.utc))
        recent = Counter(e.get("event_type", e.get("event", "unknown")) for stamp, e in parsed if (reference-stamp).total_seconds() <= 60)
        basic = [total, counts["created"], counts["modified"], counts["deleted"], counts["renamed"]]
        return {"features": basic, "recent_60s": dict(recent), "total_events": total,
                **{name: counts[name] for name in ("created", "modified", "deleted", "renamed")}}
