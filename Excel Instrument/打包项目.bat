@echo off
chcp 65001 >nul
title 打包Excel工具箱

echo ======================================================
echo    Excel工具箱 - 打包工具
echo ======================================================
echo.

REM 设置日期时间
set YEAR=%date:~0,4%
set MONTH=%date:~5,2%
set DAY=%date:~8,2%
set HOUR=%time:~0,2%
if "%HOUR:~0,1%"==" " set HOUR=0%HOUR:~1,1%
set MINUTE=%time:~3,2%
set SECOND=%time:~6,2%

set TIMESTAMP=%YEAR%%MONTH%%DAY%_%HOUR%%MINUTE%%SECOND%
set PACKAGE_NAME=Excel_Instrument_%TIMESTAMP%

echo 打包信息：
echo   包名: %PACKAGE_NAME%
echo   时间: %YEAR%-%MONTH%-%DAY% %HOUR:%MINUTE:%SECOND%
echo.

REM 检查7z是否安装
where 7z >nul 2>&1
if %errorlevel% == 0 (
    echo [1/2] 使用 7-Zip 打包...
    7z a -tzip "%PACKAGE_NAME%.zip" * -x!__pycache__ -x!*.pyc -x!.git -x!node_modules -x!*.log
    if %errorlevel% == 0 (
        echo [OK] 7-Zip 打包成功
    ) else (
        echo [ERROR] 7-Zip 打包失败
        pause
        exit /b 1
    )
) else (
    echo [1/2] 使用 PowerShell 打包...
    powershell -Command "Compress-Archive -Path * -DestinationPath '%PACKAGE_NAME%.zip' -Force"
    if %errorlevel% == 0 (
        echo [OK] PowerShell 打包成功
    ) else (
        echo [ERROR] PowerShell 打包失败
        pause
        exit /b 1
    )
)
echo.

echo [2/2] 验证打包结果...
if exist "%PACKAGE_NAME%.zip" (
    for %%A in ("%PACKAGE_NAME%.zip") do (
        set SIZE=%%~zA
        set /a SIZE_MB=!SIZE!/1024/1024
    )
    echo [OK] 压缩包创建成功
    echo   文件名: %PACKAGE_NAME%.zip
    echo   大小: %SIZE% bytes
    echo   位置: %CD%\%PACKAGE_NAME%.zip
    echo.
    echo ======================================================
    echo   [SUCCESS] 打包完成！
    echo ======================================================
    echo.
    echo 您可以：
    echo   1. 分发此压缩包
    echo   2. 部署到服务器
    echo   3. 备份项目
    echo.
) else (
    echo [ERROR] 压缩包创建失败
    pause
    exit /b 1
)

echo 按任意键打开压缩包所在目录...
pause >nul
explorer .

exit /b 0
