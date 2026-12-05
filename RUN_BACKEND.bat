@echo off
cd /d "%~dp0"
echo Starting RansomShield AI backend...
if exist ".venv\Scripts\python.exe" (
  .venv\Scripts\python.exe -m uvicorn backend.main:app --reload
) else (
  python -m uvicorn backend.main:app --reload
)
pause
