@echo off
chcp 65001 >nul
title Excel水印工具 - 快速启动

echo ========================================
echo    Excel水印工具 - 快速启动
echo ========================================
echo.

echo [1] 启动API服务器（后台运行）
echo [2] 打开水印功能页面
echo [3] 全部启动（服务器+页面）
echo [4] 退出
echo.

set /p choice=请选择操作 (1-4): 

if "%choice%"=="1" (
    echo 正在启动API服务器...
    start /B "Excel API Server" "D:\JetBrains\pycharm2024\anaconda3\python.exe" "c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument\server.py"
    echo API服务器已在后台启动
    echo 服务地址: http://localhost:8765
    echo.
    pause
) else if "%choice%"=="2" (
    echo 正在打开水印功能页面...
    start "" "c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument\function_pages\watermark\add_watermark.html"
    echo 已打开水印功能页面
    echo.
    pause
) else if "%choice%"=="3" (
    echo 正在启动API服务器...
    start /B "Excel API Server" "D:\JetBrains\pycharm2024\anaconda3\python.exe" "c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument\server.py"
    echo 等待服务器启动...
    timeout /t 3 /nobreak >nul
    echo 正在打开水印功能页面...
    start "" "c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument\function_pages\watermark\add_watermark.html"
    echo.
    echo ========================================
    echo 启动完成！
    echo API服务器: http://localhost:8765
    echo 页面已在新窗口打开
    echo ========================================
    echo.
    pause
) else if "%choice%"=="4" (
    exit
) else (
    echo 无效选择，请重试
    pause
    goto start
)
