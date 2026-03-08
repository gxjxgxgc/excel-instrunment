@echo off
chcp 65001 >nul
echo ============================================================
echo 清理构建文件
echo ============================================================
echo.

echo [1/3] 删除 build 目录...
if exist "build" (
    rmdir /s /q "build"
    echo    已删除
) else (
    echo    不存在，跳过
)

echo.
echo [2/3] 删除 dist 目录...
if exist "dist" (
    rmdir /s /q "dist"
    echo    已删除
) else (
    echo    不存在，跳过
)

echo.
echo [3/3] 删除 .spec 文件...
if exist "*.spec" (
    del /q "*.spec"
    echo    已删除
) else (
    echo    不存在，跳过
)

echo.
echo ============================================================
echo 清理完成
echo ============================================================
pause
