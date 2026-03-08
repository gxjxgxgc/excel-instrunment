@echo off
cd /d "%~dp0"
start "Excel Server" D:\JetBrains\pycharm2024\anaconda3\python.exe server.py
timeout /t 3 /nobreak >nul
start http://localhost:8765
