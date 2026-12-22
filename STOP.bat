@echo off
title AI SSC BOARD EXAM COMMAND CENTER - SHUTDOWN
color 0E
echo Stopping Frontend (Port 3000) and Backend (Port 5000)...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":3000 " ^| findstr "LISTENING"') do taskkill /F /T /PID %%a >nul 2>nul
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":5000 " ^| findstr "LISTENING"') do taskkill /F /T /PID %%a >nul 2>nul
echo All servers stopped safely.
timeout /t 2
