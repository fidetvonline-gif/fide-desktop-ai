@echo off
cd /d %~dp0
if exist .venv\Scripts\activate.bat call .venv\Scripts\activate.bat
echo Jarvis core starting at http://127.0.0.1:8765
start "" http://127.0.0.1:8765
python run_jarvis.py
pause
