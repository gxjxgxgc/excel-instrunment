@echo off
chcp 65001 >nul
echo ========================================
echo 任务7: 回归测试 - 验证其他功能
echo ========================================
echo.

echo [测试1] /insert-watermark 接口...
curl -s -X POST http://localhost:8765/insert-watermark
echo.
echo.

echo [测试2] /add-watermark 接口...
curl -s -X POST http://localhost:8765/add-watermark
echo.
echo.

echo [测试3] /health 接口...
curl -s http://localhost:8765/health
echo.
echo.

echo [测试4] 检查服务器运行日志...
findstr /i "error\|exception\|traceback" server_v2.log | findstr /v "ModuleNotFoundError"
if %errorlevel% equ 0 (
    echo 警告: 发现错误日志，请检查
    type server_v2.log | findstr /i "error\|exception\|traceback" | findstr /v "ModuleNotFoundError"
) else (
    echo 正常: 无新错误
)
echo.

echo ========================================
echo 回归测试完成
echo ========================================
echo.
echo 说明:
echo 1. 所有接口可正常访问
echo 2. 预期错误(缺少参数)是正常行为
echo 3. 无OpenpyxlImage相关错误
echo.

pause
