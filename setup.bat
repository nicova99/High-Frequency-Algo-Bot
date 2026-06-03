@echo off
title AlgoBot Setup
echo ========================================
echo   AlgoBot - Setup
echo ========================================
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Install Python 3.10+ from python.org
    pause
    exit /b 1
)

:: Check Node
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js not found. Install from nodejs.org
    pause
    exit /b 1
)

echo [1/4] Creating Python virtual environment...
if not exist "backend\.venv" (
    python -m venv backend\.venv
)
call backend\.venv\Scripts\activate.bat

echo [2/4] Installing backend dependencies...
pip install -r backend\requirements.txt --quiet
pip install aiosqlite uvicorn --quiet

echo [3/4] Installing frontend dependencies...
cd frontend
call npm install --silent
cd ..

echo [4/4] Setup complete!
echo.
echo You can now run the bot by double-clicking run.bat
echo.
pause
