@echo off
cd /d "%~dp0"
echo ========================================
echo       RansomShield AI - Setup
echo ========================================
if not exist ".venv\Scripts\python.exe" (
  echo Creating Python virtual environment...
  python -m venv .venv
  if errorlevel 1 goto failed
)
echo Installing Python dependencies...
.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto failed
echo Installing frontend dependencies...
npm install
if errorlevel 1 goto failed
echo.
echo Setup complete. Open two terminals in this folder and run RUN_BACKEND.bat and RUN_FRONTEND.bat.
pause
exit /b 0
:failed
echo.
echo Setup failed. Check the error above and verify Python, pip and Node.js are installed.
pause
exit /b 1
