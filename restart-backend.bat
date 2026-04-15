@echo off
REM Kill any Python processes
echo Stopping backend...
taskkill /F /IM python.exe /T 2>nul
timeout /t 2

REM Start backend
echo Starting backend...
cd /d d:\TPM\Team-Project-Managment
python main.py
