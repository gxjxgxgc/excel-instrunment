@echo off
echo ========================================
echo 启动Excel水印服务 (Matplotlib版本)
echo ========================================
echo.
cd /d "c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument"

echo 正在验证Matplotlib安装...
python -c "import matplotlib; print('Matplotlib版本:', matplotlib.__version__)" 2>&1
if errorlevel 1 (
    echo [错误] Matplotlib未安装或有问题
    pause
    exit /b 1
)

echo.
echo 正在验证server.py语法...
python -m py_compile server.py
if errorlevel 1 (
    echo [错误] server.py语法检查失败
    pause
    exit /b 1
)

echo [成功] 语法检查通过
echo.
echo 正在启动服务...
echo 服务地址: http://localhost:8765
echo 健康检查: http://localhost:8765/health
echo.
echo 按 Ctrl+C 可停止服务
echo ========================================
echo.

python server.py

pause
