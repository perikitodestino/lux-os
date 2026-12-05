@echo off
if not exist "%~dp0.venv\Scripts\pythonw.exe" (
  echo Instala primero el entorno de la aplicacion. Consulta README.md.
  pause
  exit /b 1
)
start "" "%~dp0.venv\Scripts\pythonw.exe" "%~dp0main.py"
