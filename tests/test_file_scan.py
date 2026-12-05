from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_single_file_scan_returns_hash_and_does_not_store_file():
    response = client.post(
        "/monitoring/scan-file",
        files={"upload": ("notes.txt", b"safe demo text", "text/plain")},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["filename"] == "notes.txt"
    assert len(data["sha256"]) == 64
    assert data["stored"] is False
    assert data["executed"] is False
    assert data["risk_level"] == "Low"


def test_single_file_scan_flags_misleading_executable_extension():
    response = client.post(
        "/monitoring/scan-file",
        files={"upload": ("invoice.pdf.exe", b"demo bytes", "application/octet-stream")},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["risk_level"] == "High"
    assert any("double extension" in item for item in data["indicators"])


def test_single_file_scan_rejects_files_over_limit():
    response = client.post(
        "/monitoring/scan-file",
        files={"upload": ("large.bin", b"x" * (10 * 1024 * 1024 + 1), "application/octet-stream")},
    )
    assert response.status_code == 413
