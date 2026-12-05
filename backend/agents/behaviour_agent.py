from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

SUSPICIOUS_SUFFIXES = {".locked", ".encrypted", ".crypt", ".enc", ".locky", ".demo_locked"}


def _timestamp(event):
    try:
        value = datetime.fromisoformat(str(event.get("timestamp", "")).replace("Z", "+00:00"))
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    except (ValueError, TypeError):
        return None


def behaviour_agent(events):
    counts = Counter(e.get("event_type", e.get("event", "unknown")) for e in events)
    timestamps = [(ts, e) for e in events if (ts := _timestamp(e)) is not None]
    now = max((ts for ts, _ in timestamps), default=datetime.now(timezone.utc))
    recent = [e for ts, e in timestamps if (now - ts).total_seconds() <= 60]
    recent_counts = Counter(e.get("event_type", e.get("event", "unknown")) for e in recent)
    suspicious_names = []
    for event in events:
        path = event.get("destination") or event.get("path") or ""
        if Path(str(path)).suffix.lower() in SUSPICIOUS_SUFFIXES:
            suspicious_names.append(str(path))
    unique_paths = len({str(e.get("path", "")) for e in events if e.get("path")})
    reasons = []
    if recent_counts["renamed"] >= 5:
        reasons.append(f"{recent_counts['renamed']} rename events occurred within about 60 seconds")
    if recent_counts["modified"] >= 20:
        reasons.append(f"{recent_counts['modified']} modifications occurred within about 60 seconds")
    if recent_counts["deleted"] >= 10:
        reasons.append(f"{recent_counts['deleted']} deletions occurred within about 60 seconds")
    if suspicious_names:
        reasons.append(f"{len(suspicious_names)} file path(s) use a suspicious-looking extension")
    return {
        "total_events": len(events), "unique_files": unique_paths,
        **{f"{kind}_files": counts.get(kind, 0) for kind in ("created", "modified", "deleted", "renamed")},
        "recent_60s": dict(recent_counts), "suspicious_extensions": suspicious_names[:25],
        "suspicious_behaviour": bool(reasons), "reasons": reasons,
    }
