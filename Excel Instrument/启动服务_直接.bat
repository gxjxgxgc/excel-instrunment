@echo off
cd /d "%~dp0"
echo ========================================
echo 启动Excel工具箱后端服务
echo ========================================
echo.
echo Python路径: D:\JetBrains\pycharm2024\anaconda3\python.exe
echo 工作目录: %cd%
echo 监听端口: 8765
echo.
echo 正在启动服务器...
echo.
"D:\JetBrains\pycharm2024\anaconda3\python.exe" server_v2.py
pause
