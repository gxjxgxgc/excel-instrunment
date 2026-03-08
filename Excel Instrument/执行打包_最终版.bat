@echo off
chcp 65001 >nul
cd /d "c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument"
echo ====================================
echo 开始打包 Excel Instrument
echo ====================================
echo 当前目录: %CD%
echo 当前时间: %date% %time%
echo.

D:\JetBrains\pycharm2024\Python313\python.exe build_exe.py > 打包输出.log 2>&1

echo.
echo ====================================
echo 打包完成！
echo ====================================
echo 查看完整日志: 打包输出.log
echo.
if exist "dist\Excel_Instrument.exe" (
    echo 成功生成可执行文件: dist\Excel_Instrument.exe
    dir "dist\Excel_Instrument.exe"
) else (
    echo 未找到可执行文件，请查看日志了解详情
)
echo.
pause
