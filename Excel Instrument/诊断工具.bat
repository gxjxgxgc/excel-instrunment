@echo off
chcp 65001 >nul
title Excel工具箱 - 诊断工具

echo ========================================
echo  Excel工具箱 - 诊断工具
echo ========================================
echo.

echo [1/5] 检查服务器状态...
curl -s http://localhost:8765/health >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] 服务器运行正常
) else (
    echo [ERROR] 服务器未运行或无法访问
    echo.
    echo 请启动服务器：
    echo D:\JetBrains\pycharm2024\anaconda3\python.exe server_v2.py
    echo.
    pause
    exit /b 1
)
echo.

echo [2/5] 检查 Python 进程...
tasklist | findstr python.exe >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Python 进程运行中
    tasklist | findstr python.exe
) else (
    echo [WARNING] 未发现 Python 进程
)
echo.

echo [3/5] 检查端口占用...
netstat -ano | findstr ":8765" | findstr "LISTENING" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] 端口 8765 正在监听
    netstat -ano | findstr ":8765" | findstr "LISTENING"
) else (
    echo [ERROR] 端口 8765 未被监听
)
echo.

echo [4/5] 检查文件完整性...
if exist "function_pages\watermark\add_watermark.html" (
    echo [OK] 水印页面文件存在
) else (
    echo [ERROR] 水印页面文件不存在
)

if exist "src\css\style.css" (
    echo [OK] 样式文件存在
) else (
    echo [ERROR] 样式文件不存在
)

if exist "server_v2.py" (
    echo [OK] 服务器文件存在
) else (
    echo [ERROR] 服务器文件不存在
)
echo.

echo [5/5] 测试 API 端点...
echo 测试 /insert-watermark 端点：
curl -s -X POST http://localhost:8765/insert-watermark
echo.
echo.
echo [OK] 诊断完成
echo.
echo ========================================
echo  诊断总结
echo ========================================
echo  如果所有检查都显示 [OK]，则系统正常
echo  如果有任何 [ERROR]，请按照提示修复
echo.
pause
