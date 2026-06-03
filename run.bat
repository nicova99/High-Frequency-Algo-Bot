@echo off
title AlgoBot
cd /d "%~dp0"

echo ========================================
echo   AlgoBot - Starting...
echo ========================================
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Install Python 3.10+ from https://python.org
    pause
    exit /b 1
)

:: Check Node
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js not found. Install from https://nodejs.org
    pause
    exit /b 1
)

:: Install backend deps if needed
if not exist "backend\.venv" (
    echo [1/3] Creating virtual environment...
    python -m venv backend\.venv
    call backend\.venv\Scripts\activate.bat
    pip install -r backend\requirements.txt --quiet
    pip install aiosqlite uvicorn apscheduler --quiet
) else (
    call backend\.venv\Scripts\activate.bat
)

:: Install frontend deps if needed
if not exist "frontend\node_modules" (
    echo [2/3] Installing frontend dependencies...
    cd frontend
    call npm install --silent
    cd ..
)

echo [3/3] Starting servers...
echo.

:: Start backend (Python/FastAPI)
start "AlgoBot Backend" cmd /k "title AlgoBot Backend && call backend\.venv\Scripts\activate.bat && python run_local.py"

:: Wait for backend to start
timeout /t 4 /nobreak >nul

:: Start frontend (Vite/React)
start "AlgoBot Frontend" cmd /k "title AlgoBot Frontend && cd frontend && npm run dev"

:: Open browser
timeout /t 3 /nobreak >nul
start http://localhost:3000

echo.
echo  Backend:  http://localhost:8000
echo  Frontend: http://localhost:3000
echo  API Docs: http://localhost:8000/docs
echo.
echo  Close the server windows to stop AlgoBot.
echo.
pause
