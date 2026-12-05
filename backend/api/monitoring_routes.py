from pathlib import Path
from threading import RLock
from datetime import datetime, timezone
import os
import string
import hashlib
from fastapi import APIRouter, HTTPException, Query, UploadFile, File
from pydantic import BaseModel, Field
from backend.monitoring.file_monitor import FileMonitor
from backend.monitoring.event_handler import EventHandler

router = APIRouter(prefix="/monitoring", tags=["Monitoring"])
event_handler = EventHandler()
monitor = None
monitor_lock = RLock()
monitor_started_at = None

class StartInput(BaseModel):
    folder: str = Field(min_length=1, max_length=2048)


def _roots():
    if os.name == "nt":
        import ctypes
        bitmask = ctypes.windll.kernel32.GetLogicalDrives()
        return [f"{letter}:\\" for index, letter in enumerate(string.ascii_uppercase) if bitmask & (1 << index)]
    return ["/"]


@router.get("/browse")
def browse_folders(path: str | None = Query(default=None, max_length=2048)):
    """List local directories for the browser-based folder picker."""
    roots = _roots()
    if not path:
        return {"current_path": "", "parent": None, "roots": roots, "directories": [], "error": None}
    try:
        current = Path(path).expanduser().resolve(strict=True)
        if not current.is_dir():
            raise HTTPException(status_code=400, detail="The selected path is not a folder.")
        parent = str(current.parent) if current.parent != current else None
        directories = []
        try:
            for child in current.iterdir():
                try:
                    if child.is_dir() and not child.is_symlink():
                        directories.append({"name": child.name, "path": str(child)})
                except OSError:
                    continue
        except PermissionError:
            raise HTTPException(status_code=403, detail="Permission denied while reading this folder.")
        directories.sort(key=lambda item: item["name"].casefold())
        return {"current_path": str(current), "parent": parent, "roots": roots, "directories": directories[:300], "truncated": len(directories) > 300, "error": None}
    except HTTPException:
        raise
    except (OSError, RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=f"Cannot open folder: {exc}")


@router.post("/scan-file")
async def scan_single_file(upload: UploadFile = File(...)):
    """Safely inspect an uploaded file's metadata and basic risk indicators.

    The file is read in memory only, never executed or saved to disk. This is a
    demonstration heuristic, not an antivirus or malware verdict.
    """
    filename = Path(upload.filename or "unnamed").name
    if not filename or filename in {".", ".."}:
        raise HTTPException(status_code=400, detail="Choose a valid file.")
    content = await upload.read(10 * 1024 * 1024 + 1)
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File is larger than the 10 MB demo scan limit.")
    if not content:
        raise HTTPException(status_code=400, detail="The selected file is empty.")

    suffix = Path(filename).suffix.lower()
    risky_extensions = {".exe", ".dll", ".scr", ".bat", ".cmd", ".ps1", ".vbs", ".js", ".hta", ".msi", ".com"}
    ransomware_extensions = {".locked", ".encrypted", ".crypt", ".crypted", ".locky", ".wncry", ".demo_locked"}
    reasons = []
    risk = "Low"
    if suffix in ransomware_extensions:
        risk = "High"
        reasons.append("The filename uses an extension commonly associated with encrypted or locked files.")
    elif suffix in risky_extensions:
        risk = "Review"
        reasons.append("This file type can contain executable code. Only open it if you trust its source.")
    if len(Path(filename).suffixes) > 1 and any(ext.lower() in {".pdf", ".doc", ".docx", ".jpg", ".png"} for ext in Path(filename).suffixes[:-1]) and suffix in risky_extensions:
        risk = "High"
        reasons.append("The file has a misleading double extension that disguises an executable file type.")
    if not reasons:
        reasons.append("No basic filename-extension warning was found. This does not prove the file is safe.")

    return {
        "filename": filename,
        "size_bytes": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
        "content_type": upload.content_type or "application/octet-stream",
        "extension": suffix or "(none)",
        "risk_level": risk,
        "indicators": reasons,
        "stored": False,
        "executed": False,
        "disclaimer": "Demo heuristic only. This is not antivirus scanning and cannot confirm whether file contents are malicious."
    }


@router.post("/start")
def start_monitoring(data: StartInput):
    global monitor, monitor_started_at
    try:
        target = Path(data.folder).expanduser().resolve(strict=True)
        if not target.is_dir():
            raise ValueError("Choose an existing folder, not a file.")
        with monitor_lock:
            if monitor and monitor.active and monitor.folder == target:
                return {"message": "Monitoring is already active", "status": "active", "folder": str(monitor.folder), "started_at": monitor_started_at}
            if monitor:
                monitor.stop()
            monitor = FileMonitor(str(target), event_handler.handle_event)
            monitor.start()
            if not monitor.active:
                raise RuntimeError("The file monitor did not start. Check folder permissions and try again.")
            monitor_started_at = datetime.now(timezone.utc).isoformat()
        return {"message": "Folder monitoring started", "status": "active", "folder": str(monitor.folder), "started_at": monitor_started_at}
    except (ValueError, OSError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/stop")
def stop_monitoring():
    global monitor_started_at
    with monitor_lock:
        folder = str(monitor.folder) if monitor else None
        if monitor:
            monitor.stop()
        monitor_started_at = None
    return {"message": "Monitoring stopped", "status": "inactive", "folder": folder}


@router.get("/status")
def monitoring_status():
    with monitor_lock:
        active = bool(monitor and monitor.active)
        folder = str(monitor.folder) if monitor else None
        started_at = monitor_started_at if active else None
        monitor_error = getattr(monitor, "last_error", None) if monitor else None
    return {"monitoring": active, "status": "active" if active else "inactive", "folder": folder, "started_at": started_at, "monitor_error": monitor_error, "watch_backend": "watchdog" if getattr(monitor, "uses_watchdog", False) else "polling" if monitor else None}


@router.get("/events")
def get_events(limit: int = 200):
    events = event_handler.get_events()
    return {"events": events[:max(1, min(limit, 1000))], "total": len(events)}


@router.delete("/events")
def clear_events():
    event_handler.clear_events()
    return {"message": "Event history cleared"}
