@echo off
chcp 65001 >nul
echo ====================================
echo 重启服务器 (修复版)
echo ====================================
echo.

taskkill /F /IM python.exe 2>nul
timeout /t 2 /nobreak >nul

echo 清理缓存...
powershell -Command "Get-ChildItem -Path 'c:/Users/Administrator/Desktop/Excel Instrument 2.7.10.3 (2) (2)/Excel Instrument' -Recurse -Filter '__pycache__' -Directory | Remove-Item -Recurse -Force"
echo.

echo 启动服务器...
cd /d "c:/Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument"
start "Excel Instrument Server" "D:/JetBrains/pycharm2024/anaconda3/python.exe" server_v2.py

echo.
echo 服务器正在启动，请稍候...
timeout /t 3 /nobreak >nul
echo.
echo 服务器已启动，请访问 http://localhost:8765
echo.
pause
