@echo off
cd /d "%~dp0"
py -m pip install PySide6 || goto :fail
start "" pyw companion.py
exit /b
:fail
echo Install Python from python.org first.
pause
