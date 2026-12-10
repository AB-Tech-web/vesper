@echo off
cd /d "%~dp0"
where python >nul 2>nul && (start "" /min python server.py) || (start "" /min py server.py)
timeout /t 2 >nul
start chrome --app=http://localhost:8000
