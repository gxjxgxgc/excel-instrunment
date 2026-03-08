@echo off
title Clean Python Processes
echo Cleaning Python processes...
echo.

taskkill /F /IM python.exe

echo.
echo All Python processes have been terminated.
echo.
echo Wait a few seconds for ports to be released...
timeout /t 5 >nul

echo.
echo Done. You can now start the services manually.
echo.
pause
