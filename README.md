# RansomShield AI

RansomShield AI is a student mini-project demonstrating local file-system monitoring, behaviour-based ransomware indicators, a teaching Random Forest classifier, a five-stage analysis workflow, local knowledge retrieval, an optional Gemini assistant and PDF reporting.

> **Safety and scope:** This is an educational demonstration, not antivirus or endpoint detection software. Alerts and scores are indicators, not proof of infection. Run tests only in the included `test_environment` folder using harmless dummy files. It does not encrypt, delete, quarantine or automatically modify user files.

## Features

- React dashboard with Overview, Live Monitoring, Threat Analysis, AI Assistant, Reports and Help.
- Backend-assisted folder browser for selecting folders on the computer running the API.
- Recursive file monitoring for create, modify, delete and rename events using Watchdog; a slower polling fallback is available if Watchdog is missing.
- Live event list, event-type filter, status details, clear-event action and bounded persistent JSONL event history.
- Behaviour indicators for rapid rename/modify/delete bursts and suspicious-looking extensions.
- Teaching Random Forest prediction plus a separate transparent heuristic risk score and reason list.
- Five-stage workflow: Monitoring, Behaviour, Investigation, Risk and Response.
- Local TF-IDF knowledge-base retrieval and optional Gemini answers; offline guidance works without a key.
- PDF report with session details, activity, risk reasons, classifier output and recommended actions.
- Safe normal and suspicious activity simulators that write only into unique subfolders under `test_environment`.

## Requirements

- Python 3.10 or newer
- Node.js 18 or newer and npm

## Setup on Windows

1. Extract the ZIP.
2. Open the extracted **RansomShield AI** folder in VS Code (the folder containing `backend`, `frontend`, `simulator`, `requirements.txt` and `package.json`).
3. Run `SETUP.bat` once, or run these commands from that folder:

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
npm install
```

4. Start the backend in terminal 1:

```powershell
python -m uvicorn backend.main:app --reload
```

5. Start the frontend in terminal 2, from the same project folder:

```powershell
npm run dev
```

6. Open the Vite URL shown in the terminal (normally `http://localhost:5173`). The API docs are at `http://127.0.0.1:8000/docs`.

You can also use `RUN_BACKEND.bat` and `RUN_FRONTEND.bat` after setup.

## First safe test

1. Open **Live monitoring**.
2. Press **Browse folders** and navigate to the project's `test_environment` folder. The folder browser lists folders on the backend computer, not the browser computer.
3. Select the folder and press **Start monitoring**. Confirm the status changes to active.
4. Open a third terminal in the project folder and run one simulator:

```powershell
python simulator/normal_simulator.py
```

or:

```powershell
python simulator/suspicious_simulator.py
```

5. Return to Live monitoring. Events should appear in the activity log. The suspicious simulator creates dummy `.txt` files and renames some to `.demo_locked`; it never encrypts or damages files.
6. Open **Threat analysis** and run the review.
7. Open **AI assistant** to ask questions. The interface shows whether Gemini or offline guidance is active.
8. Open **Reports** and download the PDF.

To test individual events, create, edit, rename and delete disposable text files inside the selected test folder while monitoring is active. Do not select Windows, system, application or personal document folders for the demonstration.

## Optional Gemini configuration

1. Copy `.env.example` to `.env` in the project root.
2. Put your own API key after `GEMINI_API_KEY=` with no quotation marks or spaces, and keep `GEMINI_MODEL=gemini-2.5-flash` (or another model enabled for your account).
3. Save `.env` and restart the backend. Never commit `.env` or share the key. If no key is configured or Gemini is unavailable, the assistant uses offline guidance.

## How the analysis works

- **Monitoring Agent:** normalises file-system events.
- **Behaviour Agent:** counts events, examines the recent 60-second activity window, checks distinct paths and looks for selected suspicious-looking extensions.
- **Investigation Agent:** retrieves relevant local knowledge-base passages.
- **Risk Agent:** calculates a transparent heuristic score and lists the reasons behind it.
- **Response Agent:** provides non-destructive recommendations for human review.

The Random Forest dataset is intentionally small (24 labelled teaching examples). Its confidence is not a real-world probability and must not be presented as validated ransomware detection accuracy. The rule-based risk indicator and ML classifier are separate outputs and may disagree.

## Data and privacy

Captured events are stored locally in `data/events.jsonl` and bounded in memory for the current process. Clearing events empties the local event log. The log stores file paths and timestamps; treat it as potentially sensitive and do not share it without checking its contents. No cloud upload is required for monitoring. Gemini receives the question and retrieved knowledge context when configured; do not include confidential file contents in prompts.

## Tests and build checks

From the project root:

```powershell
python -m pytest -q
npm install
npm run build
```

The backend tests exercise the API, folder browsing, event capture, agents, ML fallback and retrieval. The frontend production build verifies JSX/module bundling. Re-run both checks after changing code. See `VERIFICATION_REPORT.md` for the exact checks completed for this archive and the checks that still require your Windows laptop.

## Project structure

- `backend/api/` — FastAPI routes
- `backend/monitoring/` — folder monitor, event store and features
- `backend/agents/` — five-stage workflow
- `backend/ml/` — small teaching dataset and classifier
- `backend/generative_ai/` — Gemini integration and offline fallback
- `backend/rag/` and `backend/knowledge_base/` — local retrieval
- `backend/reports/` — PDF generation
- `frontend/src/` — React interface
- `simulator/` — harmless test activity
- `test_environment/` — safe demonstration workspace
- `tests/` — automated backend tests

## One-time individual file check

On **Live monitoring**, use **Browse files** to open your computer's native file picker (Windows File Explorer in a desktop browser). Select one file to send it to the local backend for a basic indicator check. The demo accepts files up to 10 MB. The backend reads the file in memory, calculates a SHA-256 hash, checks its filename extension for a few obvious indicators, and does not save or execute the uploaded file. This is a lightweight educational heuristic, **not antivirus scanning** and it cannot certify that a file is safe. Continuous folder monitoring remains a separate feature.

The browser deliberately does not expose the full local path of a selected file; it sends the selected file contents and filename to the backend.
