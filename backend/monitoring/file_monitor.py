from pathlib import Path
from threading import Event, Thread, Lock
import time

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
    WATCHDOG_AVAILABLE = True
except ImportError:
    Observer = None
    WATCHDOG_AVAILABLE = False
    class FileSystemEventHandler:
        pass


class FileMonitorHandler(FileSystemEventHandler):
    def __init__(self, callback): self.callback = callback
    def on_created(self, event):
        if not event.is_directory: self.callback({"event_type": "created", "path": event.src_path})
    def on_modified(self, event):
        if not event.is_directory: self.callback({"event_type": "modified", "path": event.src_path})
    def on_deleted(self, event):
        if not event.is_directory: self.callback({"event_type": "deleted", "path": event.src_path})
    def on_moved(self, event):
        if not event.is_directory: self.callback({"event_type": "renamed", "path": event.src_path, "destination": event.dest_path})


class FileMonitor:
    def __init__(self, folder, callback):
        self.folder = Path(folder).expanduser().resolve(strict=True)
        if not self.folder.is_dir():
            raise ValueError("Choose an existing folder to monitor")
        self.callback = callback
        self.observer = None
        self.lock = Lock()
        self._stop = Event()
        self._snapshot = {}
        self.last_error = None
        self.uses_watchdog = WATCHDOG_AVAILABLE

    @property
    def active(self):
        return bool(self.observer and self.observer.is_alive())

    def _scan(self):
        current = {}
        for path in self.folder.rglob('*'):
            try:
                if path.is_file() and not path.is_symlink():
                    stat = path.stat()
                    current[str(path)] = (stat.st_mtime_ns, stat.st_size, getattr(stat, 'st_ino', 0))
            except OSError:
                continue
        return current

    def _poll(self):
        try:
            while not self._stop.wait(0.20):
                current = self._scan()
                old_paths, new_paths = set(self._snapshot), set(current)
                removed, added = old_paths - new_paths, new_paths - old_paths
                removed_by_inode = {self._snapshot[p][2]: p for p in removed if self._snapshot[p][2]}
                paired_added, paired_removed = set(), set()
                for new_path in added:
                    inode = current[new_path][2]
                    old_path = removed_by_inode.get(inode)
                    if inode and old_path:
                        self.callback({"event_type": "renamed", "path": old_path, "destination": new_path})
                        paired_added.add(new_path); paired_removed.add(old_path)
                for path in added - paired_added: self.callback({"event_type": "created", "path": path})
                for path in removed - paired_removed: self.callback({"event_type": "deleted", "path": path})
                for path in old_paths & new_paths:
                    if self._snapshot[path][:2] != current[path][:2]:
                        self.callback({"event_type": "modified", "path": path})
                self._snapshot = current
        except Exception as exc:
            self.last_error = str(exc)
            self._stop.set()

    def start(self):
        with self.lock:
            if self.active: return
            self._stop.clear()
            self.last_error = None
            if WATCHDOG_AVAILABLE:
                from watchdog.observers import Observer as WatchdogObserver
                observer = WatchdogObserver()
                observer.schedule(_WatchdogHandler(self.callback), str(self.folder), recursive=True)
                observer.start()
                self.observer = observer
            else:
                # Establish the baseline before returning from Start so the first
                # user-created file cannot race with the polling thread startup.
                self._snapshot = self._scan()
                self.observer = Thread(target=self._poll, daemon=True, name="RansomShieldFolderMonitor")
                self.observer.start()

    def stop(self):
        with self.lock:
            observer = self.observer
            if not observer: return
            if WATCHDOG_AVAILABLE and not isinstance(observer, Thread): observer.stop()
            self._stop.set()
        observer.join(timeout=5)
        with self.lock:
            self.observer = None


if WATCHDOG_AVAILABLE:
    from watchdog.events import FileSystemEventHandler as _WatchdogBase
    class _WatchdogHandler(_WatchdogBase):
        def __init__(self, callback): self.callback = callback
        def on_created(self, event):
            if not event.is_directory: self.callback({"event_type": "created", "path": event.src_path})
        def on_modified(self, event):
            if not event.is_directory: self.callback({"event_type": "modified", "path": event.src_path})
        def on_deleted(self, event):
            if not event.is_directory: self.callback({"event_type": "deleted", "path": event.src_path})
        def on_moved(self, event):
            if not event.is_directory: self.callback({"event_type": "renamed", "path": event.src_path, "destination": event.dest_path})
