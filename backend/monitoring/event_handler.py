from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
import json
import os


class EventHandler:
    """Thread-safe bounded event store with a small JSONL session history."""
    def __init__(self, max_events=5000, storage_path=None):
        self.max_events = max_events
        self.storage_path = Path(storage_path) if storage_path else Path(__file__).resolve().parents[2] / "data" / "events.jsonl"
        self.events = []
        self._next_id = 1
        self.lock = Lock()
        self._load()

    def _load(self):
        try:
            if self.storage_path.exists():
                for line in self.storage_path.read_text(encoding="utf-8").splitlines()[-self.max_events:]:
                    try:
                        item = json.loads(line)
                        self.events.append(item)
                        self._next_id = max(self._next_id, int(item.get("id", 0)) + 1)
                    except (ValueError, TypeError):
                        continue
        except OSError:
            # Monitoring remains available if persistence is not writable.
            self.events = []

    def handle_event(self, event):
        now = datetime.now(timezone.utc)
        with self.lock:
            item = {
                "id": self._next_id,
                "event_type": event.get("event_type", event.get("event", "unknown")),
                "path": str(event.get("path", event.get("file", ""))),
                "destination": str(event["destination"]) if event.get("destination") else None,
                "timestamp": now.isoformat(),
            }
            # Watchdog can emit several modify notifications for one quick write.
            if item["event_type"] == "modified" and self.events:
                previous = self.events[-1]
                try:
                    age = (now - datetime.fromisoformat(previous["timestamp"])).total_seconds()
                except (ValueError, KeyError):
                    age = 99
                if previous.get("event_type") == "modified" and previous.get("path") == item["path"] and age < 0.25:
                    return previous
            self._next_id += 1
            self.events.append(item)
            self.events = self.events[-self.max_events:]
            try:
                self.storage_path.parent.mkdir(parents=True, exist_ok=True)
                with self.storage_path.open("a", encoding="utf-8") as stream:
                    stream.write(json.dumps(item, ensure_ascii=False) + "\n")
                # Keep the persistent log bounded as well as the in-memory list.
                if self.storage_path.stat().st_size > 5_000_000:
                    self.storage_path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in self.events), encoding="utf-8")
            except OSError:
                pass
        return item

    def get_events(self):
        with self.lock:
            return list(reversed(self.events))

    def clear_events(self):
        with self.lock:
            self.events.clear()
            try:
                self.storage_path.parent.mkdir(parents=True, exist_ok=True)
                self.storage_path.write_text("", encoding="utf-8")
            except OSError:
                pass
