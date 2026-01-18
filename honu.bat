@echo off
SETLOCAL EnableDelayedExpansion

:: =============================================================================
:: BongoSruti Development Script (Windows)
:: Runs both backend (FastAPI) and frontend (React) in development mode
:: =============================================================================

:: Colors (Note: Only work in modern Windows Terminal, else appear as text)
set "BLUE=[94m"
set "GREEN=[92m"
set "YELLOW=[93m"
set "RED=[91m"
set "NC=[0m"

echo %BLUE%=================================================%NC%
echo %BLUE%     BongoSruti Development Server (Win)%NC%
echo %BLUE%=================================================%NC%

:: Get the script directory
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

:: Create logs directory
if not exist "logs" mkdir logs

:: Log file with timestamp (Format: YYYYMMDD_HHMMSS)
set "t=%time: =0%"
set "LOG_FILE=logs\dev_%date:~10,4%%date:~4,2%%date:~7,2%_%t:~0,2%%t:~3,2%%t:~6,2%.log"

echo %YELLOW%Logs will be saved to: %LOG_FILE%%NC%

:: Check for Python virtual environment
if not exist "env" (
    echo %YELLOW%Creating virtual environment...%NC%
    python -m venv env
    echo %GREEN%Virtual environment created%NC%
)

:: Activate environment and check/install backend deps
echo %BLUE%Checking Backend dependencies...%NC%
call env\Scripts\activate
pip show fastapi >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo %YELLOW%Installing backend dependencies...%NC%
    pip install -r backend\requirements.txt
)

:: Check frontend node_modules
if not exist "frontend\node_modules" (
    echo %YELLOW%Installing frontend dependencies...%NC%
    cd frontend
    call yarn install
    cd ..
)

echo.
echo %GREEN%Starting servers...%NC%
echo.

:: Start Backend in a new window
echo %BLUE%[Backend] Starting FastAPI on http://localhost:8000%NC%
start "BongoSruti Backend" cmd /k "call env\Scripts\activate && cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

:: Small delay for backend
timeout /t 2 /nobreak >nul

:: Start Frontend in a new window
echo %BLUE%[Frontend] Starting React on http://localhost:3000%NC%
set "BROWSER=none"
start "BongoSruti Frontend" cmd /k "cd frontend && npm start"

echo.
echo %GREEN%=================================================%NC%
echo %GREEN%     Servers are running!%NC%
echo %GREEN%=================================================%NC%
echo.
echo    Frontend:    http://localhost:3000
echo    Backend API: http://localhost:8000
echo    API Docs:    http://localhost:8000/docs
echo.
echo %YELLOW%Close the individual server windows to stop them.%NC%
pause