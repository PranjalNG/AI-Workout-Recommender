@echo off
echo ========================================
echo Workout AI - Virtual Environment Setup
echo ========================================
echo.

REM Check if venv exists
if exist venv\Scripts\activate.bat (
    echo Virtual environment found!
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
    echo.
    echo ✓ Virtual environment activated successfully!
    echo.
    echo You can now run:
    echo   python run_server.py
    echo.
    echo To deactivate, type: deactivate
    echo.
    cmd /k
) else (
    echo Virtual environment not found.
    echo.
    echo Creating new virtual environment...
    python -m venv venv
    echo.
    echo Virtual environment created!
    echo.
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
    echo.
    echo Installing dependencies...
    pip install --upgrade pip
    pip install -r backend/requirements.txt
    echo.
    echo ========================================
    echo ✓ Setup complete!
    echo ========================================
    echo.
    echo Virtual environment is now active.
    echo You can now run: python run_server.py
    echo.
    cmd /k
)

