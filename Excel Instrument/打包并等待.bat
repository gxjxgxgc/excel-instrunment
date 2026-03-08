@echo off
chcp 65001 >nul
title Excel Instrument 打包中...
echo ====================================
echo 开始打包 Excel Instrument
echo ====================================
echo.
cd /d "%~dp0"
echo 当前目录: %CD%
echo.
python build_exe.py
echo.
echo ====================================
if %ERRORLEVEL% EQU 0 (
    echo 打包成功！
) else (
    echo 打包失败，错误代码: %ERRORLEVEL%
)
echo ====================================
pause
