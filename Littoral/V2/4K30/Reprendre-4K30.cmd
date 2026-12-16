@echo off
setlocal
cd /d "%~dp0"
start "" pythonw.exe "%~dp0Atelier\production.py"
if exist "%~dp0Suivi.html" start "" "%~dp0Suivi.html"
