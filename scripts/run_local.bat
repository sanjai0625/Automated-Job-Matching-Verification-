@echo off
REM Run the app using the project's virtualenv Python
REM Usage: from project root run scripts\run_local.bat
set VENV=.venv\Scripts\python.exe
if not exist %VENV% (
  echo Virtualenv python not found at %VENV%
  echo Create a venv with: python -m venv .venv
  echo Then install deps: .\.venv\Scripts\pip.exe install -r web_app\requirements.txt
  exit /b 1
)
set FLASK_APP=web_app.app
set FLASK_ENV=development
%VENV% -m flask run --host 127.0.0.1 --port 5000
