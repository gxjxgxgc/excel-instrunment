@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在运行诊断...
"D:\JetBrains\pycharm2024\anaconda3\python.exe" diagnose_and_start.py < nul > diagnosis_result.txt 2>&1
echo 诊断完成,查看 diagnosis_result.txt 了解详情
type diagnosis_result.txt
pause
