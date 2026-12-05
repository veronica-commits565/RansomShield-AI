@echo off
cd /d "%~dp0"
echo Starting RansomShield AI frontend...
if not exist "node_modules" (
  echo Frontend dependencies are missing. Run SETUP.bat first.
  pause
  exit /b 1
)
npm run dev
pause
