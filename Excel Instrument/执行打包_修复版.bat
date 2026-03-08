@echo off
chcp 65001 >nul
cd /d "c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument"
echo ====================================
echo 开始打包 Excel Instrument
echo ====================================
echo 当前目录: %CD%
echo.
python build_exe.py
if %ERRORLEVEL% EQU 0 (
    echo.
    echo ====================================
    echo 打包成功！
    echo ====================================
) else (
    echo.
    echo ====================================
    echo 打包失败，错误代码: %ERRORLEVEL%
    echo ====================================
)
pause
