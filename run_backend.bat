@echo off
REM Starts the DeepProof backend and opens the browser.
REM Run this from the project root (DeepProof folder).

cd /d "%~dp0"
echo Starting DeepProof backend (Flask)...
start "" "http://127.0.0.1:5000"
python Backend\app.py
