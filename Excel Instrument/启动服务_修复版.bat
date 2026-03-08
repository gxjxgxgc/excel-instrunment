@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo Excel工具箱 - 启动服务器(修复版)
echo ========================================
echo.
echo 修复内容:
echo   1. 添加 get_business_service 导出
echo   2. 修复监控模块编码问题
echo.
echo Python: D:\JetBrains\pycharm2024\anaconda3\python.exe
echo 目录: %cd%
echo.
echo 正在启动...
echo.
"D:\JetBrains\pycharm2024\anaconda3\python.exe" server_v2.py

echo.
echo ========================================
echo 服务器已停止
echo ========================================
pause
