@echo off
chcp 65001 >nul
echo =====================================================
echo       Excel水印功能 - 完整测试脚本
echo =====================================================
echo.

echo [1/5] 检查服务器状态...
curl -s http://localhost:8765/health >nul 2>&1
if %errorlevel% == 0 (
    echo [OK] 服务器运行正常
) else (
    echo [ERROR] 服务器未运行
    pause
    exit /b 1
)
echo.

echo [2/5] 测试水印API端点...
curl -X POST http://localhost:8765/insert-watermark -F "file=@test_watermark.xlsx" -F "watermark_type=text" -F "text=测试水印" -F "font_size=36" -F "color=#FF0000" -F "opacity=0.3" -F "rotation=45" -o output.xlsx -s
if %errorlevel% == 0 (
    echo [OK] API调用成功
    if exist output.xlsx (
        echo [OK] 输出文件已生成: output.xlsx
    ) else (
        echo [WARNING] 输出文件未生成，请检查响应内容
    )
) else (
    echo [ERROR] API调用失败
)
echo.

echo [3/5] 检查生成的文件...
if exist output.xlsx (
    for %%A in (output.xlsx) do echo [OK] 文件大小: %%~zA 字节
) else (
    echo [ERROR] 输出文件不存在
)
echo.

echo [4/5] 清理测试文件...
if exist output.xlsx del output.xlsx
if exist test_watermark.xlsx del test_watermark.xlsx
if exist test_watermark_result.xlsx del test_watermark_result.xlsx
if exist watermark_test.png del watermark_test.png
echo [OK] 清理完成
echo.

echo [5/5] 启动前端HTTP服务器...
tasklist | findstr "python.*8000" >nul 2>&1
if %errorlevel% == 0 (
    echo [INFO] 前端服务器已在运行
) else (
    echo 正在启动前端服务器...
    start "Excel水印服务-前端" cmd /k "cd /d "%~dp0" && python -m http.server 8000"
    timeout /t 3 /nobreak >nul
    echo [OK] 前端服务器已启动
)
echo.

echo =====================================================
echo            测试完成！
echo =====================================================
echo.
echo 后端服务: http://localhost:8765
echo 前端服务: http://localhost:8000
echo.
echo 访问测试页面:
echo   http://localhost:8000/test_watermark_service.html
echo   http://localhost:8000/function_pages/watermark/add_watermark.html
echo.
echo =====================================================
echo.
echo 按任意键退出...
pause >nul
