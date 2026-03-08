@echo off
cd /d "c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument"
start /B "Excel水印服务" "D:\JetBrains\pycharm2024\anaconda3\python.exe" server.py > server_output.log 2>&1
echo 服务器启动中...
timeout /t 5 /nobreak >nul
echo 测试服务器状态...
curl http://localhost:8765/health
echo.
echo 服务器已启动
