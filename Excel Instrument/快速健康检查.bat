@echo off
chcp 65001 >nul
echo ========================================
echo 服务器健康检查 - 任务4
echo ========================================
echo.

echo 检查1: 8765端口监听状态
netstat -ano | findstr 8765
echo.

echo 检查2: Python进程状态
powershell -Command "Get-Process python -ErrorAction SilentlyContinue | Select-Object Id, ProcessName"
echo.

echo 检查3: 服务器健康接口
curl -s http://localhost:8765/health
echo.
echo.

echo ========================================
if %errorlevel% equ 0 (
    echo ✓ CP3检查点达成: 服务器健康检查通过
) else (
    echo ✗ CP3检查点未达成: 健康检查失败
)
echo ========================================
pause
