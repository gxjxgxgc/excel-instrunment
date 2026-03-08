@echo off
chcp 65001 >nul
title 诊断连接问题

echo ======================================================
echo    Excel水印服务 - 连接问题诊断工具
echo ======================================================
echo.

echo [诊断步骤 1/6] 检查Python环境
echo ------------------------------------------------------
python --version
if %errorlevel% == 0 (
    echo ✅ Python已安装
) else (
    echo ❌ Python未找到，请先安装Python 3.7+
    pause
    exit /b 1
)
echo.

echo [诊断步骤 2/6] 检查依赖库
echo ------------------------------------------------------
echo 检查Flask...
python -c "import flask" 2>nul
if %errorlevel% == 0 (
    echo ✅ Flask已安装
    python -c "import flask; print('   版本:', flask.__version__)"
) else (
    echo ❌ Flask未安装
)

echo 检查openpyxl...
python -c "import openpyxl" 2>nul
if %errorlevel% == 0 (
    echo ✅ openpyxl已安装
    python -c "import openpyxl; print('   版本:', openpyxl.__version__)"
) else (
    echo ❌ openpyxl未安装
)

echo 检查Pillow...
python -c "import PIL" 2>nul
if %errorlevel% == 0 (
    echo ✅ Pillow已安装
    python -c "import PIL; print('   版本:', PIL.__version__)"
) else (
    echo ❌ Pillow未安装
)
echo.

echo [诊断步骤 3/6] 检查8765端口占用
echo ------------------------------------------------------
netstat -ano | findstr ":8765" | findstr "LISTENING"
if %errorlevel% == 0 (
    echo ⚠️  检测到8765端口被占用
    echo.
    echo 占用该端口的进程：
    for /f "tokens=1,2,3,4,5" %%a in ('netstat -ano ^| findstr ":8765" ^| findstr "LISTENING"') do (
        echo    PID: %%e
        tasklist | findstr %%e
    )
    echo.
    echo 建议：运行 taskkill /F /IM python.exe 清理
) else (
    echo ✅ 8765端口空闲
)
echo.

echo [诊断步骤 4/6] 测试服务连通性
echo ------------------------------------------------------
echo 正在测试 http://localhost:8765/health ...
curl -s -m 5 http://localhost:8765/health >nul 2>&1
if %errorlevel% == 0 (
    echo ✅ 服务响应正常
    echo.
    echo 服务信息：
    curl -s http://localhost:8765/health
) else (
    echo ❌ 服务无响应或未启动
    echo.
    echo 可能的原因：
    echo   1. Python服务未启动
    echo   2. 防火墙阻止连接
    echo   3. 服务在非8765端口运行
)
echo.

echo [诊断步骤 5/6] 检查HTTP服务器
echo ------------------------------------------------------
netstat -ano | findstr ":8000" | findstr "LISTENING"
if %errorlevel% == 0 (
    echo ✅ HTTP服务器（端口8000）正在运行
) else (
    echo ⚠️  HTTP服务器（端口8000）未运行
    echo.
    echo 启动命令：python -m http.server 8000
)
echo.

echo [诊断步骤 6/6] 检查Python进程
echo ------------------------------------------------------
tasklist | findstr "python.exe"
if %errorlevel% == 0 (
    echo.
    echo 发现以下Python进程在运行：
    tasklist | findstr "python.exe"
    echo.
    echo 如果有多个Python进程可能导致冲突，可以运行：
    echo   taskkill /F /IM python.exe
) else (
    echo ✅ 没有Python进程在运行
)
echo.

echo ======================================================
echo    诊断完成
echo ======================================================
echo.

if %errorlevel% == 0 (
    echo ✅ 基本检查通过，服务应该可以正常工作
) else (
    echo ⚠️  发现了一些问题，请查看上方的详细信息
)
echo.

echo 下一步操作建议：
echo.
echo 1. 如果所有检查都通过，直接打开：
echo    http://localhost:8000/test_watermark_service.html
echo.
echo 2. 如果发现问题，运行"一键启动服务.bat"自动修复
echo.
echo 3. 如果问题依然存在，查看"连接问题解决方案.md"
echo.

pause
