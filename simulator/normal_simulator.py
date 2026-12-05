"""Create harmless normal-looking file activity inside test_environment only."""
from pathlib import Path
from datetime import datetime
import time

root = Path(__file__).resolve().parents[1] / "test_environment" / "normal" / datetime.now().strftime("run_%Y%m%d_%H%M%S")
root.mkdir(parents=True, exist_ok=True)
for i in range(10):
    path = root / f"normal_file_{i}.txt"
    path.write_text("This is harmless RansomShield normal-activity test data.\n", encoding="utf-8")
    time.sleep(0.2)
print(f"Normal activity simulation completed safely in: {root}")
