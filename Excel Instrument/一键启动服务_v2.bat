@echo off
chcp 65001 >nul
echo ========================================
echo Excel工具箱 - 一键启动服务
echo ========================================
echo.

cd /d "%~dp0"

echo [1/3] 清理旧进程...
taskkill /F /IM python.exe >nul 2>&1
timeout /t 2 >nul

echo [2/3] 检查Python环境...
"D:\JetBrains\pycharm2024\anaconda3\python.exe" --version
if errorlevel 1 (
    echo 错误: Python未找到或无法运行
    pause
    exit /b 1
)

echo [3/3] 启动服务器...
echo.
echo ========================================
echo 服务器信息:
echo   Python: D:\JetBrains\pycharm2024\anaconda3\python.exe
echo   端口: 8765
echo   工作目录: %cd%
echo ========================================
echo.
echo 正在启动,请稍候...
echo.

start "Excel水印服务" cmd /k "cd /d "%~dp0" && "D:\JetBrains\pycharm2024\anaconda3\python.exe" server_v2.py"

timeout /t 5 >nul

echo.
echo ========================================
echo 检查服务状态...
echo ========================================
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://localhost:8765/health' -UseBasicParsing -TimeoutSec 5; Write-Host '✓ 服务启动成功!'; Write-Host '  状态码:' $response.StatusCode } catch { Write-Host '✗ 服务启动失败,请检查错误信息' }"

echo.
echo ========================================
echo 提示:
echo   - 查看服务器日志,请查看新打开的命令行窗口
echo   - 如果启动失败,请检查是否有端口被占用
echo   - 按 Ctrl+C 可停止服务器
echo ========================================
echo.

pause
