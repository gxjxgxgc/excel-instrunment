@echo off
chcp 65001 >nul
echo ========================================
echo 任务1: 环境与依赖验证
echo ========================================
echo.

echo [1/4] 检查Python版本...
python --version
if %errorlevel% neq 0 (
    echo 错误: Python未安装或未加入PATH
    pause
    exit /b 1
)
echo.
echo.

echo [2/4] 检查Flask导入...
python -c "import flask; print('✓ Flask导入成功')"
if %errorlevel% neq 0 (
    echo 错误: Flask导入失败
    pause
    exit /b 1
)
echo.
echo.

echo [3/4] 检查openpyxl导入...
python -c "import openpyxl; print('✓ openpyxl导入成功')"
if %errorlevel% neq 0 (
    echo 错误: openpyxl导入失败
    pause
    exit /b 1
)
echo.
echo.

echo [4/4] 检查OpenpyxlImage导入...
python -c "from openpyxl.drawing.image import Image as OpenpyxlImage; print('✓ OpenpyxlImage导入成功')"
if %errorlevel% neq 0 (
    echo 错误: OpenpyxlImage导入失败
    pause
    exit /b 1
)
echo.
echo.

echo ========================================
echo ✓ CP1检查点达成: 所有依赖验证通过
echo ========================================
echo.
echo 验证完成时间:
date /t
time /t

pause
