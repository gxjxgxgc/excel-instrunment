@echo off
cd /d "%~dp0"
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Excel水印服务*" >nul 2>&1
timeout /t 2 >nul
start "Excel水印服务-后端" cmd /k "cd /d "%~dp0" && D:\JetBrains\pycharm2024\anaconda3\python.exe server_v2.py"
timeout /t 3 >nul
start http://localhost:8765/health
