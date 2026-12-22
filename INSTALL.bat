@echo off
title AI SSC BOARD EXAM COMMAND CENTER - INSTALLER
color 0B
cd /d "%~dp0"

echo ============================================================================
echo          AI SSC BOARD EXAM COMMAND CENTER - SYSTEM INSTALLATION
echo ============================================================================
echo.

echo [1/6] Checking Node.js installation...
where node >nul 2>nul
if %errorlevel% neq 0 (
    color 0C
    echo [ERROR] Node.js is NOT installed. Please install Node.js LTS from https://nodejs.org/
    pause
    exit /b 1
)

echo [2/6] Checking npm installation...
where npm >nul 2>nul
if %errorlevel% neq 0 (
    color 0C
    echo [ERROR] npm is NOT available.
    pause
    exit /b 1
)

echo [3/6] Creating local folders for Homework, Uploads, and SQLite Database...
if not exist "Homework" mkdir "Homework"
if not exist "uploads\notes" mkdir "uploads\notes"
if not exist "uploads\exercises" mkdir "uploads\exercises"
if not exist "uploads\chat" mkdir "uploads\chat"
if not exist "backend\data" mkdir "backend\data"
if not exist "backend\backups" mkdir "backend\backups"

echo [4/6] Checking .env configuration...
if not exist ".env" (
    copy /Y ".env.example" ".env" >nul
    echo       Created .env from .env.example.
)

echo [5/6] Installing Backend and Frontend packages...
cd /d "%~dp0backend"
call npm install --no-audit --no-fund
if %errorlevel% neq 0 (
    color 0C
    echo [ERROR] Backend npm install failed.
    pause
    exit /b 1
)

cd /d "%~dp0frontend"
call npm install --no-audit --no-fund
if %errorlevel% neq 0 (
    color 0C
    echo [ERROR] Frontend npm install failed.
    pause
    exit /b 1
)

echo [6/6] Initializing SQLite Database with semiClass8, semiClass9, and semiClass10 Syllabus...
cd /d "%~dp0backend"
call npm run db:init
if %errorlevel% neq 0 (
    color 0C
    echo [ERROR] Database initialization failed.
    pause
    exit /b 1
)

cd /d "%~dp0"
color 0A
echo.
echo ============================================================================
echo   INSTALLATION COMPLETED SUCCESSFULLY!
echo   Double-click START.bat to launch http://localhost:3000
echo ============================================================================
pause
