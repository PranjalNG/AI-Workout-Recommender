@echo off
echo ========================================
echo Starting Workout AI Backend Server
echo ========================================
echo.

REM Activate virtual environment
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo ERROR: Virtual environment not found!
    echo Please run activate_venv.bat first to create the virtual environment.
    pause
    exit /b 1
)

echo Virtual environment activated.
echo.
echo Starting backend server...
echo Backend will be available at: http://localhost:8000
echo.
echo Press CTRL+C to stop the server.
echo.

python run_server.py

pause

