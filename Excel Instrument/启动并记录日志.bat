@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在启动服务器...
"D:\JetBrains\pycharm2024\anaconda3\python.exe" server_v2.py > server_startup.log 2>&1
echo 服务器已停止,查看 server_startup.log 了解详情
pause
