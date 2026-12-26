@echo off
cd /d "%~dp0"
py -m pip install PySide6 pyinstaller
py -m PyInstaller --noconsole --onefile --add-data "assets/cat;assets/cat" companion.py
pause
