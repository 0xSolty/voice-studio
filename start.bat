@echo off
title Voice Studio
cd /d "%~dp0"
if not exist .venv (
  echo Run install.bat first.
  pause
  exit /b
)
call .venv\Scripts\activate
python app.py
pause
