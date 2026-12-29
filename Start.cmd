@echo off
cd /d "%~dp0"
py -3 -c "import psutil" 2>nul || py -3 -m pip install -r requirements.txt
py -3 blackbox.py
pause
