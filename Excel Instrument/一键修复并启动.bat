@echo off
chcp 65001 >nul
title Excel工具箱 - 一键修复并启动
color 0A

echo ================================================================
echo   Excel工具箱 - 一键修复并启动服务
echo ================================================================
echo.

REM 设置Python路径
set PYTHON_PATH=D:\JetBrains\pycharm2024\anaconda3\python.exe

REM 检查Python是否存在
echo [步骤1] 检查Python环境...
if not exist "%PYTHON_PATH%" (
    echo [错误] Python不存在: %PYTHON_PATH%
    echo 请确认Python安装路径是否正确
    pause
    exit /b 1
)
"%PYTHON_PATH%" --version
if errorlevel 1 (
    echo [错误] Python无法运行
    pause
    exit /b 1
)
echo [OK] Python环境检查通过
echo.

REM 清理旧进程
echo [步骤2] 清理旧进程...
taskkill /F /IM python.exe >nul 2>&1
timeout /t 2 >nul
echo [OK] 进程清理完成
echo.

REM 检查并安装Flask
echo [步骤3] 检查Flask安装...
"%PYTHON_PATH%" -c "import flask" 2>nul
if errorlevel 1 (
    echo [提示] Flask未安装，正在自动安装...
    "%PYTHON_PATH%" -m pip install flask -q
    if errorlevel 1 (
        echo [警告] Flask安装失败，尝试使用国内镜像...
        "%PYTHON_PATH%" -m pip install flask -i https://pypi.tuna.tsinghua.edu.cn/simple -q
    )
) else (
    echo [OK] Flask已安装
)
echo.

REM 安装所有依赖（可选）
echo [步骤4] 检查项目依赖...
if exist requirements.txt (
    echo 正在安装依赖包（如已安装会自动跳过）...
    "%PYTHON_PATH%" -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple -q
    if errorlevel 1 (
        echo [警告] 部分依赖安装失败，但核心服务应该可以运行
    )
    echo [OK] 依赖检查完成
)
echo.

REM 启动后端服务
echo [步骤5] 启动后端服务（端口8765）...
cd /d "%~dp0"
if exist server_v2.py (
    start "Excel后端服务-8765" cmd /k "%PYTHON_PATH% server_v2.py"
) else if exist server.py (
    start "Excel后端服务-8765" cmd /k "%PYTHON_PATH% server.py"
) else (
    echo [错误] 找不到后端服务文件 server_v2.py 或 server.py
    pause
    exit /b 1
)
timeout /t 5 >nul
echo [OK] 后端服务启动中...
echo.

REM 启动前端服务
echo [步骤6] 启动前端服务（端口8000）...
start "Excel前端服务-8000" cmd /k "%PYTHON_PATH% -m http.server 8000"
timeout /t 3 >nul
echo [OK] 前端服务启动中...
echo.

REM 等待服务完全启动
echo [步骤7] 等待服务启动完成...
timeout /t 5 >nul
echo.

REM 测试连接
echo [步骤8] 测试服务连接...
curl -s http://localhost:8765/health >nul 2>&1
if errorlevel 1 (
    echo [警告] 后端服务可能未完全启动，请等待10秒后再试
) else (
    echo [OK] 后端服务连接成功
)

curl -s http://localhost:8000/index.html >nul 2>&1
if errorlevel 1 (
    echo [警告] 前端服务可能未完全启动，请等待5秒后再试
) else (
    echo [OK] 前端服务连接成功
)
echo.

echo ================================================================
echo   服务启动完成！
echo ================================================================
echo.
echo 访问地址：
echo   - 主页:     http://localhost:8000/index.html
echo   - 教程:     http://localhost:8000/tutorial.html
echo   - 后端检测: http://localhost:8765/health
echo.
echo 重要提示：
echo   1. 请保持打开的两个黑色命令窗口，关闭窗口会停止服务
echo   2. 如果访问失败，请等待30秒后刷新页面重试
echo   3. 后端服务窗口应该显示 "Running on http://0.0.0.0:8765"
echo   4. 前端服务窗口应该显示 "Serving HTTP on port 8000"
echo.
echo 故障排除：
echo   - 如果仍然无法访问，双击 "诊断连接问题.bat"
echo   - 如果需要查看启动日志，查看 server_v2.log
echo   - 如果端口被占用，双击 "清理进程.bat" 重新启动
echo.

REM 自动打开浏览器
echo 正在打开浏览器...
timeout /t 2 >nul
start http://localhost:8000/index.html

echo.
echo 按任意键关闭此窗口（不会影响服务）...
pause >nul
