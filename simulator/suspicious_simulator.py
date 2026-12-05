"""Harmless ransomware-like activity simulation; creates/renames dummy text files only."""
from pathlib import Path
from datetime import datetime
import json
import time

folder = Path(__file__).resolve().parents[1] / "test_environment" / "suspicious" / datetime.now().strftime("run_%Y%m%d_%H%M%S")
folder.mkdir(parents=True, exist_ok=True)
events = []
for i in range(15):
    filename = folder / f"document_{i}.txt"
    filename.write_text("SAFE RansomShield simulation data. This file is not encrypted.\n", encoding="utf-8")
    events.append({"filename": str(filename), "event_type": "created"})
    time.sleep(0.25)
for i in range(8):
    old = folder / f"document_{i}.txt"
    new = folder / f"document_{i}.demo_locked"
    old.rename(new)
    time.sleep(0.25)
    events.append({"filename": str(new), "event_type": "renamed"})
(folder / "events.json").write_text(json.dumps(events, indent=2), encoding="utf-8")
print(f"Harmless suspicious-pattern simulation completed in: {folder}")
print("No files were encrypted or damaged.")
