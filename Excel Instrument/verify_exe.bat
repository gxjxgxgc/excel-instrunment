@echo off
chcp 65001 >nul
echo ============================================================
echo Excel Instrument EXE 功能验证
echo ============================================================
echo.

REM 检查是否已打包
if not exist "dist\Excel_Instrument.exe" (
    echo [错误] 未找到可执行文件
    echo 请先运行 打包为exe.bat 进行打包
    pause
    exit /b 1
)

REM 运行测试脚本
echo [信息] 开始功能测试...
echo.

python test_exe.py

if errorlevel 1 (
    echo.
    echo [错误] 测试失败
    echo 请检查错误信息并重试
) else (
    echo.
    echo [成功] 测试通过
)

pause
