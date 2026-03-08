@echo off
chcp 65001 >nul
title Excel工具箱 - 正确启动方式

echo ========================================
echo  Excel工具箱 - 正确启动方式
echo ========================================
echo.

REM 设置 Anaconda Python 路径
set PYTHON_PATH=D:\JetBrains\pycharm2024\anaconda3\python.exe

echo [1/3] 检查并清理进程...
taskkill /F /IM python.exe 2>nul
if %errorlevel% equ 0 (
    echo [OK] 已清理旧进程
) else (
    echo [OK] 没有旧进程
)
timeout /t 2 /nobreak >nul
echo.

echo [2/3] 启动服务器...
cd /d "%~dp0"
start "Excel工具箱服务器" cmd /k "%PYTHON_PATH% server_v2.py"
echo [OK] 服务器正在启动...
timeout /t 5 /nobreak >nul
echo.

echo [3/3] 验证服务器...
curl -s http://localhost:8765/health >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] 服务器启动成功！
    echo.
    echo ========================================
    echo  重要提示
    echo ========================================
    echo.
    echo  服务器地址: http://localhost:8765
    echo  健康检查: http://localhost:8765/health
    echo.
    echo  访问方式：
    echo  1. 双击打开 HTML 文件
    echo  2. 或在浏览器中输入文件路径
    echo.
    echo  示例页面：
    echo  function_pages\watermark\add_watermark.html
    echo.
    echo  按任意键打开水印页面...
    pause >nul
    start "" "function_pages\watermark\add_watermark.html"
) else (
    echo [ERROR] 服务器启动失败！
    echo.
    echo 请检查：
    echo  1. Python 是否已安装
    echo  2. 8765 端口是否被占用
    echo  3. 查看服务器窗口的错误信息
    echo.
    pause
)

exit /b 0
