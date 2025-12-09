@echo off
echo ========================================
echo Starting Workout AI Frontend
echo ========================================
echo.

cd frontend

echo Installing dependencies (if needed)...
call npm install

echo.
echo Starting frontend development server...
echo Frontend will be available at: http://localhost:3000
echo.
echo Press CTRL+C to stop the server.
echo.

call npm start

pause

