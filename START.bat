@echo off
title AI SSC BOARD EXAM COMMAND CENTER - LAUNCHER
color 0B
cd /d "%~dp0"

if not exist "backend\node_modules" call INSTALL.bat
if not exist "frontend\node_modules" call INSTALL.bat
if not exist ".env" copy /Y ".env.example" ".env" >nul

set BACKEND_RUNNING=0
set FRONTEND_RUNNING=0

netstat -ano | findstr ":5000 " | findstr "LISTENING" >nul 2>nul
if %errorlevel% equ 0 set BACKEND_RUNNING=1

netstat -ano | findstr ":3000 " | findstr "LISTENING" >nul 2>nul
if %errorlevel% equ 0 set FRONTEND_RUNNING=1

if "%BACKEND_RUNNING%"=="0" (
    echo [STARTING] Backend API Server on port 5000...
    start "SSC Backend Server (5000)" /min cmd /c "cd /d "%~dp0backend" && npm run start"
) else (
    echo [STATUS] Backend server already active on port 5000.
)

if "%FRONTEND_RUNNING%"=="0" (
    echo [STARTING] Desktop UI Server on port 3000...
    start "SSC Frontend UI (3000)" /min cmd /c "cd /d "%~dp0frontend" && npm run dev"
) else (
    echo [STATUS] Frontend server already active on port 3000.
)

echo [WAIT] Waiting for http://localhost:3000 to respond...
set /a ATTEMPTS=0
:WAIT_LOOP
set /a ATTEMPTS+=1
powershell -NoProfile -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:3000' -UseBasicParsing -TimeoutSec 2; exit 0 } catch { exit 1 }" >nul 2>nul
if %errorlevel% equ 0 goto READY
if %ATTEMPTS% geq 25 goto READY
timeout /t 1 /nobreak >nul
goto WAIT_LOOP

:READY
echo [READY] Opening http://localhost:3000 in default browser...
start "" "http://localhost:3000"
timeout /t 4
