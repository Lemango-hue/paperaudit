@echo off
cd /d "%~dp0"
title paperaudit
if not exist ".venv\Scripts\python.exe" (
  echo Setting up paperaudit for the first time, about a minute...
  powershell -NoProfile -ExecutionPolicy Bypass -File setup.ps1
  if errorlevel 1 (
    echo.
    pause
    exit /b 1
  )
)
".venv\Scripts\python.exe" app.py
pause
