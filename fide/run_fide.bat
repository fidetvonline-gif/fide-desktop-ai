@echo off
cd /d %~dp0
echo Fide core starting at http://127.0.0.1:8765
start http://127.0.0.1:8765
python run_fide.py
pause
