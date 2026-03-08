@echo off
chcp 65001 >nul
title Excel水印服务 - 一键启动工具

REM 设置Anaconda Python路径
set PYTHON_PATH=D:\JetBrains\pycharm2024\anaconda3\python.exe

echo ======================================================
echo    Excel水印服务 - 一键启动工具
echo ======================================================
echo.

echo [1/4] 检查并清理冲突的端口占用...
netstat -ano | findstr ":8765" | findstr "LISTENING" >nul 2>&1
if %errorlevel% == 0 (
    echo 检测到8765端口被占用，正在清理...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8765" ^| findstr "LISTENING"') do (
        taskkill /F /PID %%a >nul 2>&1
    )
    timeout /t 2 >nul
    echo [OK] 端口清理完成
) else (
    echo [OK] 8765端口空闲，无需清理
)
echo.

echo [2/4] 检查Python环境...
%PYTHON_PATH% --version >nul 2>&1
if %errorlevel% == 0 (
    %PYTHON_PATH% --version
    echo [OK] Python已安装
) else (
    echo [ERROR] 未找到Python，请先安装Python 3.7+
    pause
    exit /b 1
)
echo.

echo [3/4] 检查依赖库...
%PYTHON_PATH% -c "import flask" >nul 2>&1
if %errorlevel% == 0 (
    echo [OK] Flask已安装
) else (
    echo [ERROR] Flask未安装，正在安装...
    %PYTHON_PATH% -m pip install flask flask-cors openpyxl pillow matplotlib
)
echo.

echo [4/4] 启动Excel水印服务...
echo ======================================================
echo 服务将在以下地址启动：
echo   后端服务: http://localhost:8765
echo   前端页面: http://localhost:8000
echo ======================================================
echo.
echo 提示：
echo   - 请不要关闭此窗口
echo   - 停止服务请按 Ctrl+C
echo   - 在浏览器中打开 http://localhost:8000/test_watermark_service.html 测试
echo.
echo 按任意键启动服务...
pause >nul

echo.
echo 正在启动服务...
echo.

REM 启动后端服务（新窗口）
start "Excel水印服务-后端" cmd /k "cd /d "%~dp0" && %PYTHON_PATH% server_v2.py"

REM 等待后端服务启动
timeout /t 3 >nul

REM 检查服务是否启动成功
curl -s http://localhost:8765/health >nul 2>&1
if %errorlevel% == 0 (
    echo.
    echo [OK] 后端服务启动成功！
    echo.
    echo 正在启动前端HTTP服务器...
    echo.

    REM 启动前端HTTP服务器（新窗口）
    start "Excel水印服务-前端" cmd /k "cd /d "%~dp0" && %PYTHON_PATH% -m http.server 8000"

    timeout /t 2 >nul

    echo.
    echo ======================================================
    echo   [SUCCESS] 所有服务已成功启动！
    echo ======================================================
    echo.
    echo 访问地址：
    echo   • 测试页面: http://localhost:8000/test_watermark_service.html
    echo   • 主功能:   http://localhost:8000/function_pages/watermark/add_watermark_to_images.html
    echo   • 后端健康: http://localhost:8765/health
    echo.
    echo 提示：两个命令行窗口会保持打开状态
    echo.
) else (
    echo.
    echo [ERROR] 后端服务启动失败！
    echo 请检查错误信息并重试
    echo.
    pause
)

exit /b 0
