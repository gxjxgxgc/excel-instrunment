@echo off
chcp 65001 >nul
echo ============================================================
echo Excel Instrument 完整打包发布流程
echo ============================================================
echo.
echo 此脚本将执行以下操作:
echo   1. 清理旧的构建文件
echo   2. 打包项目为 EXE
echo   3. 运行功能测试
echo   4. 创建发布包
echo.
echo 按任意键继续，或按 Ctrl+C 取消...
pause >nul

REM 步骤1: 清理
echo.
echo ============================================================
echo 步骤 1/4: 清理旧文件
echo ============================================================
call clean_build.bat
if errorlevel 1 goto :error

REM 步骤2: 打包
echo.
echo ============================================================
echo 步骤 2/4: 打包项目
echo ============================================================
call 打包为exe.bat
if errorlevel 1 goto :error

REM 步骤3: 测试
echo.
echo ============================================================
echo 步骤 3/4: 功能测试
echo ============================================================
echo [提示] 测试会启动服务器，完成后会自动停止
echo.

REM 提供跳过测试的选项
echo 是否要运行功能测试？^(推荐^)
echo 1. 是 - 运行完整测试
echo 2. 否 - 跳过测试
echo.
set /p TEST_CHOICE=请选择 (1 或 2): 

if "%TEST_CHOICE%"=="1" (
    call verify_exe.bat
    if errorlevel 1 (
        echo.
        echo [警告] 测试失败，但发布包仍会创建
        echo [提示] 建议修复问题后重新打包
        pause
    )
) else (
    echo [跳过] 已跳过功能测试
)

REM 步骤4: 创建发布包
echo.
echo ============================================================
echo 步骤 4/4: 创建发布包
echo ============================================================
call create_release_package.bat
if errorlevel 1 goto :error

REM 完成
echo.
echo ============================================================
echo 打包发布流程完成！
echo ============================================================
echo.
echo 生成的文件:
if exist "dist\Excel_Instrument.exe" (
    echo   ✓ dist\Excel_Instrument.exe - 可执行文件
)
if exist "Excel_Instrument_v2.7.10.3_Release.zip" (
    echo   ✓ Excel_Instrument_v2.7.10.3_Release.zip - 发布包
)
echo.
echo 下一步:
echo   1. 测试 EXE 文件是否正常运行
echo   2. 将发布包分发给用户
echo   3. 上传到分发平台 ^(如需要^)
echo.
goto :end

:error
echo.
echo ============================================================
echo 打包发布流程失败
echo ============================================================
echo.
echo 请检查错误信息并重试
pause
exit /b 1

:end
pause
