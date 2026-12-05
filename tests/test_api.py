from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_health_and_assistant():
    assert client.get('/health').status_code == 200
    response = client.post('/ai/ask', json={'question': 'What is ransomware?'})
    assert response.status_code == 200
    assert response.json()['answer']


def test_report_download_is_pdf():
    response = client.get('/reports/download')
    assert response.status_code == 200
    assert response.headers['content-type'].startswith('application/pdf')
    assert response.content.startswith(b'%PDF')


def test_folder_monitoring_captures_real_file_event(tmp_path):
    import time
    start = client.post('/monitoring/start', json={'folder': str(tmp_path)})
    assert start.status_code == 200
    (tmp_path / 'hello.txt').write_text('RansomShield test')
    found = False
    deadline = time.time() + 3
    while time.time() < deadline:
        data = client.get('/monitoring/events').json()['events']
        if any(e['path'].endswith('hello.txt') and e['event_type'] == 'created' for e in data):
            found = True
            break
        time.sleep(.15)
    client.post('/monitoring/stop')
    assert found


def test_ai_status_endpoint_reports_offline_or_gemini_mode():
    response = client.get('/ai/status')
    assert response.status_code == 200
    assert 'configured' in response.json()
    assert response.json()['provider']
