@echo off
REM Spusti AE_UNITS: prednostne z .venv ve slozce projektu, jinak Pythonem z PATH.
cd /d "%~dp0"
set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

"%PY%" -c "import customtkinter" 2>nul
if errorlevel 1 (
  echo AE_UNITS nejde spustit: chybi Python nebo balicek CustomTkinter.
  echo Doinstalujete ho prikazem:  "%PY%" -m pip install -r requirements.txt
  pause
  exit /b 1
)
start "" "%PY:python=pythonw%" main.py
