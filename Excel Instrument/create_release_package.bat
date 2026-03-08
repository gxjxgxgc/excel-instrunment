@echo off
chcp 65001 >nul
echo ============================================================
echo 创建发布包
echo ============================================================
echo.

REM 检查是否已打包
if not exist "dist\Excel_Instrument.exe" (
    echo [错误] 未找到可执行文件
    echo 请先运行 打包为exe.bat 进行打包
    pause
    exit /b 1
)

set VERSION=2.7.10.3
set RELEASE_NAME=Excel_Instrument_v%VERSION%_Release
set RELEASE_DIR=%RELEASE_NAME%
set ZIP_FILE=%RELEASE_NAME%.zip

REM 创建发布目录
echo [1/6] 创建发布目录...
if exist "%RELEASE_DIR%" rmdir /s /q "%RELEASE_DIR%"
mkdir "%RELEASE_DIR%"
echo    已创建: %RELEASE_DIR%

REM 复制可执行文件
echo.
echo [2/6] 复制可执行文件...
copy "dist\Excel_Instrument.exe" "%RELEASE_DIR%\Excel_Instrument.exe" >nul
echo    已复制

REM 复制使用说明
echo.
echo [3/6] 复制使用说明...
copy "使用说明.txt" "%RELEASE_DIR%\使用说明.txt" >nul
echo    已复制

REM 创建快速启动指南
echo.
echo [4/6] 创建快速启动指南...
(
echo Excel Instrument 快速启动指南
echo ================================
echo.
echo 1. 双击 Excel_Instrument.exe 启动程序
echo 2. 等待3秒，浏览器会自动打开
echo 3. 开始使用各项功能
echo.
echo 常见问题:
echo - 如果浏览器未打开，手动访问 http://localhost:8765
echo - 端口8765被占用？使用任务管理器结束占用进程
echo - 如何停止？关闭浏览器或任务管理器中结束进程
echo.
echo 技术支持: 请查看 使用说明.txt 获取更多信息
) > "%RELEASE_DIR%\快速启动.txt"
echo    已创建

REM 创建版本信息文件
echo.
echo [5/6] 创建版本信息文件...
(
echo 版本信息
echo ========
echo.
echo 产品名称: Excel Instrument
echo 版本号: %VERSION%
echo 发布日期: %date%
echo.
echo 包含内容:
echo - Excel_Instrument.exe (可执行文件)
echo - 使用说明.txt (详细使用说明)
echo - 快速启动.txt (快速启动指南)
echo.
echo 系统要求:
echo - Windows 7/8/10/11 ^(64位^)
echo - 2GB RAM
echo - 500MB 硬盘空间
echo.
echo 注意事项:
echo - 首次启动可能需要3-5秒
echo - 请确保8765端口可用
echo - 所有数据处理在本地完成
) > "%RELEASE_DIR%\版本信息.txt"
echo    已创建

REM 创建压缩包
echo.
echo [6/6] 创建压缩包...
echo    正在压缩，请稍候...

REM 使用 PowerShell 创建压缩包
powershell -Command "Compress-Archive -Path '%RELEASE_DIR%' -DestinationPath '%ZIP_FILE%' -Force"

if exist "%ZIP_FILE%" (
    echo    已创建: %ZIP_FILE%
    
    for %%A in ("%ZIP_FILE%") do set SIZE=%%~zA
    set /a SIZE_MB=%SIZE% / 1048576
    echo    大小: 约 %SIZE_MB% MB
) else (
    echo    [错误] 创建压缩包失败
    goto :error
)

echo.
echo ============================================================
echo 发布包创建成功！
echo ============================================================
echo.
echo 发布包位置: %ZIP_FILE%
echo.
echo 发布内容:
echo   - %RELEASE_DIR%\
echo     - Excel_Instrument.exe
echo     - 使用说明.txt
echo     - 快速启动.txt
echo     - 版本信息.txt
echo.
echo 可以将 %ZIP_FILE% 分发给其他用户
echo.
goto :end

:error
echo.
echo [错误] 发布包创建失败
pause
exit /b 1

:end
pause
