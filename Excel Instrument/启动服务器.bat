@echo off
chcp 65001 >nul
title Excel水印服务启动器

echo ========================================
echo    Excel水印服务 - 启动脚本
echo ========================================
echo.

echo [1] 启动测试服务器（推荐）
echo [2] 启动完整服务器（需要完整依赖）
echo [3] 安装Python依赖
echo [4] 退出
echo.

set /p choice=请选择操作 (1-4): 

if "%choice%"=="1" (
    echo 正在启动测试服务器...
    python test_server.py
) else if "%choice%"=="2" (
    echo 正在启动完整服务器...
    python server.py
) else if "%choice%"=="3" (
    echo 正在安装依赖...
    pip install flask openpyxl Pillow
    pause
) else if "%choice%"=="4" (
    exit
) else (
    echo 无效选择，请重试
    pause
    goto start
)