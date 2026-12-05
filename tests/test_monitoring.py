from backend.monitoring.event_processor import process_events
from backend.monitoring.feature_extractor import FeatureExtractor


def test_monitoring_event_summary():
    events = [{"path": "test.txt", "event_type": "modified"}, {"path": "test2.txt", "event_type": "renamed"}]
    result = process_events(events)
    assert result["total_events"] == 2
    assert result["renamed_files"] == 1
    assert len(FeatureExtractor().extract_features(events)["features"]) == 5


def test_folder_browser_lists_directories(tmp_path):
    from fastapi.testclient import TestClient
    from backend.main import app
    client = TestClient(app)
    (tmp_path / "child-folder").mkdir()
    response = client.get("/monitoring/browse", params={"path": str(tmp_path)})
    assert response.status_code == 200
    assert any(item["name"] == "child-folder" for item in response.json()["directories"])


def test_folder_browser_rejects_file_path(tmp_path):
    from fastapi.testclient import TestClient
    from backend.main import app
    client = TestClient(app)
    file_path = tmp_path / "not-a-folder.txt"
    file_path.write_text("safe")
    response = client.get("/monitoring/browse", params={"path": str(file_path)})
    assert response.status_code == 400


def test_polling_monitor_captures_first_file_created_after_start(tmp_path):
    import time
    from backend.monitoring.file_monitor import FileMonitor
    captured = []
    monitor = FileMonitor(tmp_path, captured.append)
    monitor.start()
    (tmp_path / "first-file.txt").write_text("created immediately after start")
    deadline = time.time() + 3
    while time.time() < deadline and not any(e["event_type"] == "created" for e in captured):
        time.sleep(.1)
    monitor.stop()
    assert any(e["event_type"] == "created" for e in captured)


def test_polling_fallback_captures_spaced_create_modify_rename_delete(tmp_path, monkeypatch):
    import time
    import backend.monitoring.file_monitor as file_monitor

    monkeypatch.setattr(file_monitor, "WATCHDOG_AVAILABLE", False)
    captured = []
    monitor = file_monitor.FileMonitor(tmp_path, captured.append)
    monitor.start()
    try:
        target = tmp_path / "safe-demo.txt"
        target.write_text("first")
        time.sleep(0.28)
        target.write_text("second")
        time.sleep(0.28)
        renamed = tmp_path / "safe-demo.demo_locked"
        target.rename(renamed)
        time.sleep(0.28)
        renamed.unlink()
        deadline = time.time() + 2
        while time.time() < deadline:
            kinds = {event["event_type"] for event in captured}
            if {"created", "modified", "renamed", "deleted"}.issubset(kinds):
                break
            time.sleep(0.05)
    finally:
        monitor.stop()

    kinds = {event["event_type"] for event in captured}
    assert {"created", "modified", "renamed", "deleted"}.issubset(kinds)
