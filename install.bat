@echo off
title Voice Studio - install
cd /d "%~dp0"
echo.
echo   Voice Studio installer
echo   ----------------------
py -3.11 --version >nul 2>nul
if errorlevel 1 (
  echo   Python 3.11 not found. Installing it with winget...
  winget install -e --id Python.Python.3.11
  echo.
  echo   Close this window and double-click install.bat again.
  pause
  exit /b
)
if not exist .venv (
  echo   Creating virtual environment...
  py -3.11 -m venv .venv
)
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
  echo.
  echo   Install failed. Copy the red text above into an issue on GitHub.
  pause
  exit /b
)
python setup_models.py
echo.
echo   Done. Double-click start.bat to open the studio.
pause
