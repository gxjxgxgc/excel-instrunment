@echo off
cd /d "c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument"

echo 清理旧进程...
taskkill /F /IM python.exe >nul 2>&1

timeout /t 2 /nobreak >nul

echo 启动服务器...
start "Excel水印服务" cmd /k ""D:\JetBrains\pycharm2024\anaconda3\python.exe" server.py"

timeout /t 5 /nobreak >nul

echo 测试服务器健康状态...
curl -s http://localhost:8765/health

echo.
echo 服务器已启动！
echo.
echo 请在浏览器中打开以下页面测试水印功能:
echo http://localhost:8000/function_pages/watermark/add_watermark.html
echo.
echo 或者直接访问测试页面:
echo http://localhost:8000/test_watermark_service.html
echo.
pause
