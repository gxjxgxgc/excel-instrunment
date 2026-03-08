@echo off
chcp 65001 >nul
echo ========================================
echo Excel工具箱 - 服务器启动
echo ========================================
echo.
cd /d "%~dp0"

echo 检查Python环境...
"D:\JetBrains\pycharm2024\anaconda3\python.exe" --version
if errorlevel 1 (
    echo [错误] Python未找到
    pause
    exit /b 1
)

echo.
echo 启动服务器...
echo 服务器地址: http://localhost:8765
echo 健康检查: http://localhost:8765/health
echo.
echo 按 Ctrl+C 停止服务器
echo.

"D:\JetBrains\pycharm2024\anaconda3\python.exe" server_v2.py
