@echo off
chcp 65001 >nul
title server_v2.py 修复版本启动器

echo ========================================
echo    server_v2.py 修复版 - 启动脚本
echo ========================================
echo.

echo 正在检查依赖...
python -c "import flask" 2>nul
if errorlevel 1 (
    echo Flask 未安装，正在安装...
    pip install flask flask-cors flask-jwt-extended openpyxl pillow pandas python-docx
)

echo.
echo 正在启动 server_v2.py...
echo 服务地址: http://localhost:8765
echo.
echo 按 Ctrl+C 停止服务器
echo.

python server_v2.py

pause
