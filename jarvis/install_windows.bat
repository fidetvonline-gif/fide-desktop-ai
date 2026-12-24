@echo off
REM Jarvis v1 - Windows setup (one-time internet, then fully offline, no API keys)
cd /d %~dp0
echo [1/4] Checking Python...
python --version || (echo Install Python 3.11/3.12 from python.org first, tick "Add to PATH". & pause & exit /b 1)
echo [2/4] Creating virtual environment...
python -m venv .venv
call .venv\Scripts\activate.bat
echo [3/4] Installing core + optional voice/desktop packages...
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-optional.txt
echo [4/4] Checking Ollama (local brain)...
where ollama >nul 2>nul && (ollama pull qwen2.5:7b) || echo Ollama not found. Install from https://ollama.com/download then run: ollama pull qwen2.5:7b   ^(8GB RAM: qwen2.5:3b^)
echo.
echo Done. Start Jarvis with run_jarvis.bat
pause
