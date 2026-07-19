@echo off
echo ========================================
echo   SMS Notifications API - Demarrage
echo ========================================
cd /d %~dp0
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
pause
