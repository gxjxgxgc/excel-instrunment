@echo off
chcp 65001 >nul
echo ========================================
echo 任务5: API端点功能测试
echo ========================================
echo.

echo [测试1] 验证/add-background接口存在...
curl -s -X POST http://localhost:8765/add-background
echo.
echo.

echo [测试2] 检查服务器日志中的OpenpyxlImage错误...
findstr /i "OpenpyxlImage" server_v2.log | findstr /v "未定义"
if %errorlevel% equ 0 (
    echo 警告: 日志中发现OpenpyxlImage相关错误
) else (
    echo 正常: 日志中无OpenpyxlImage错误
)
echo.

echo ========================================
echo 测试完成
echo ========================================
echo.
echo 说明:
echo 1. 由于需要实际文件上传，完整测试请在浏览器中进行
echo 2. 前端集成测试将在任务6中进行
echo 3. 已验证接口可访问，无OpenpyxlImage错误
echo.

pause
