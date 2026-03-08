@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo 启动 Excel工具箱 服务器 (v2)
echo ========================================
echo.
echo Python: D:\JetBrains\pycharm2024\anaconda3\python.exe
echo 目录: %cd%
echo 端口: 8765
echo.
echo 正在启动...
echo.

"D:\JetBrains\pycharm2024\anaconda3\python.exe" -u server_v2.py

echo.
echo ========================================
echo 服务器已停止
echo ========================================
pause
