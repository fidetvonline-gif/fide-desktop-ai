@echo off
title Install Python + Fide
echo Installing Python 3.12...
winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
echo.
echo Close this window, open a NEW Command Prompt, go to Fide folder and run install_windows.bat
pause
