@echo off
title Start Excel Watermark Service
echo Starting Excel Watermark Service...
echo.

REM 设置Anaconda Python路径
set PYTHON_PATH=D:\JetBrains\pycharm2024\anaconda3\python.exe

REM Step 1: Clean up Python processes
echo [1/3] Cleaning up old processes...
taskkill /F /IM python.exe >nul 2>&1
timeout /t 2 >nul
echo [OK] Cleanup complete
echo.

REM Step 2: Start backend service
echo [2/3] Starting backend service...
cd /d "%~dp0"
start "Backend Server" cmd /k "%PYTHON_PATH% server.py"
timeout /t 3 >nul
echo [OK] Backend server started
echo.

REM Step 3: Start frontend server
echo [3/3] Starting frontend server...
start "Frontend Server" cmd /k "%PYTHON_PATH% -m http.server 8000"
timeout /t 2 >nul
echo [OK] Frontend server started
echo.

echo ======================================================
echo   All services started successfully!
echo ======================================================
echo.
echo Access addresses:
echo   - Test page: http://localhost:8000/test_watermark_service.html
echo   - Main app:  http://localhost:8000/function_pages/watermark/add_watermark_to_images.html
echo   - Backend health: http://localhost:8765/health
echo.
echo Note: Keep both command windows open
echo.
echo Press any key to exit this window...
pause >nul
