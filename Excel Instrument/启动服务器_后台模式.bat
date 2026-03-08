@echo off
chcp 65001 >nul
echo ========================================
echo 后台启动 server_v2.py
echo ========================================
echo.

echo 启动时间: %date% %time%
echo.

python server_v2.py > server_startup_%time:~0,2%%time:~3,2%.log 2>&1

echo.
echo 服务器已停止
