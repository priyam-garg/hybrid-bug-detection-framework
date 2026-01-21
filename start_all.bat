@echo off
echo Starting Bug Detection Framework...
echo.
echo Starting Backend Server (Port 5000)...
start "Backend Server" cmd /k "cd backend && python app.py"
timeout /t 3 /nobreak >nul

echo Starting Frontend Server (Port 8000)...
start "Frontend Server" cmd /k "cd frontend && python -m http.server 8000"
timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo Framework is starting...
echo Backend: http://localhost:5000
echo Frontend: http://localhost:8000
echo ========================================
echo.
echo Press any key to exit (servers will continue running)...
pause >nul

