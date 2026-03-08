@echo off
chcp 65001 >nul
echo ====================================
echo   Excel Instrument 打包工具
echo ====================================
echo.

cd /d "%~dp0"

echo 正在检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python环境
    pause
    exit /b 1
)

echo [成功] Python环境正常
echo.

echo 开始打包项目...
python package.py

if errorlevel 1 (
    echo.
    echo [错误] 打包失败
    pause
    exit /b 1
)

echo.
echo ====================================
echo   打包完成!
echo ====================================
echo.
echo 打包文件保存在 dist 目录中
echo.

pause
