@echo off
chcp 65001 >nul
echo ============================================================
echo Excel Instrument 自动打包脚本
echo ============================================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python
    pause
    exit /b 1
)

REM 检查PyInstaller是否安装
python -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo [信息] 未安装PyInstaller，正在安装...
    pip install pyinstaller
    if errorlevel 1 (
        echo [错误] PyInstaller安装失败
        pause
        exit /b 1
    )
)

REM 清理旧的构建文件
echo [1/4] 清理旧的构建文件...
if exist "build" rmdir /s /q "build" 2>nul
if exist "dist" rmdir /s /q "dist" 2>nul
if exist "*.spec" del /q "*.spec" 2>nul
echo [完成] 清理完成
echo.

REM 安装依赖
echo [2/4] 安装项目依赖...
pip install -r requirements.txt
if errorlevel 1 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)
echo [完成] 依赖安装完成
echo.

REM 执行打包
echo [3/4] 开始打包...
python build_exe.py
if errorlevel 1 (
    echo [错误] 打包失败
    pause
    exit /b 1
)
echo [完成] 打包完成
echo.

REM 验证输出
echo [4/4] 验证输出...
if exist "dist\Excel_Instrument.exe" (
    echo [成功] 可执行文件已生成: dist\Excel_Instrument.exe
    echo.
    echo ============================================================
    echo 打包完成！
    echo ============================================================
    echo.
    echo 可执行文件位置: dist\Excel_Instrument.exe
    echo.
    echo 使用方法:
    echo   1. 双击 Excel_Instrument.exe 启动程序
    echo   2. 程序会自动启动服务器并打开浏览器
    echo   3. 默认访问地址: http://localhost:8765
    echo.
    echo 注意事项:
    echo   - 首次启动可能需要3-5秒时间
    echo   - 请确保8765端口未被占用
    echo   - 如需停止程序，请关闭浏览器窗口或使用任务管理器
    echo.
) else (
    echo [错误] 未找到生成的可执行文件
    pause
    exit /b 1
)

pause
