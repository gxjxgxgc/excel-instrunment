@echo off
chcp 65001 >nul
title Excel工具箱服务器

cd /d "%~dp0"

echo.
echo ========================================
echo    Excel工具箱 - 服务器启动
echo ========================================
echo.
echo Python: D:\JetBrains\pycharm2024\anaconda3\python.exe
echo 端口: 8765
echo.
echo 正在启动服务器,请稍候...
echo.

"D:\JetBrains\pycharm2024\anaconda3\python.exe" server_v2.py

if errorlevel 1 (
    echo.
    echo ========================================
    echo 服务器启动失败!
    echo ========================================
    pause
    exit /b 1
)
