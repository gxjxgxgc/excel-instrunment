@echo off
chcp 65001 >nul
setlocal

REM 强制使用Anaconda Python
set PATH=D:\JetBrains\pycharm2024\anaconda3;D:\JetBrains\pycharm2024\anaconda3\Scripts;%PATH%
set PYTHON_HOME=D:\JetBrains\pycharm2024\anaconda3

cd /d "%~dp0"

echo ========================================
echo Excel工具箱 - 强制启动服务器
echo ========================================
echo.
echo Python路径: D:\JetBrains\pycharm2024\anaconda3\python.exe
echo PATH: %PYTHON_HOME%
echo.
echo 测试Python环境...
"D:\JetBrains\pycharm2024\anaconda3\python.exe" --version

echo.
echo 测试Flask导入...
"D:\JetBrains\pycharm2024\anaconda3\python.exe" -c "import flask; print('Flask version:', flask.__version__)"

echo.
echo 启动服务器...
"D:\JetBrains\pycharm2024\anaconda3\python.exe" server_v2.py

echo.
echo 服务器已停止
pause
