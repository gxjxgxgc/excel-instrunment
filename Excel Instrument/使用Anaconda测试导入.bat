@echo off
chcp 65001 >nul
echo ========================================
echo 使用Anaconda Python测试导入
echo ========================================
echo.

echo [1/3] 测试Flask导入...
"D:\JetBrains\pycharm2024\anaconda3\python.exe" -c "from flask import Flask; print('  Flask导入成功')"
if %errorlevel% neq 0 (
    echo  Flask导入失败
    pause
    exit /b 1
)

echo.
echo [2/3] 测试openpyxl导入...
"D:\JetBrains\pycharm2024\anaconda3\python.exe" -c "import openpyxl; print('  openpyxl导入成功')"
if %errorlevel% neq 0 (
    echo  openpyxl导入失败
    pause
    exit /b 1
)

echo.
echo [3/3] 测试OpenpyxlImage导入...
"D:\JetBrains\pycharm2024\anaconda3\python.exe" -c "from openpyxl.drawing.image import Image as OpenpyxlImage; print('  OpenpyxlImage导入成功')"
if %errorlevel% neq 0 (
    echo  OpenpyxlImage导入失败
    pause
    exit /b 1
)

echo.
echo.
echo ========================================
echo 所有导入测试通过
echo ========================================
pause
