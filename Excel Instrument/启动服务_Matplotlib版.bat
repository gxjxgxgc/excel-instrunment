@echo off
echo 正在启动Excel水印服务 (Matplotlib版本)...
cd /d "c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument"
start "Excel后端服务-Matplotlib版" cmd /k python server.py
echo 服务已在后台启动...
echo.
echo 服务地址: http://localhost:8765
echo 健康检查: http://localhost:8765/health
echo.
echo 等待3秒后打开浏览器...
timeout /t 3 /nobreak
start http://localhost:8765/health
echo.
echo 服务启动完成！
pause
