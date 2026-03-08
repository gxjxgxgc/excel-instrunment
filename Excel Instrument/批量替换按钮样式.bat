@echo off
chcp 65001 >nul
echo 开始批量更新按钮样式...
cd /d "%~dp0"

echo.
echo 更新 generate_from_template_api.html...
powershell -Command "(Get-Content 'function_pages\content\generate_from_template_api.html' -Raw) -replace '<button id=\"selectFileBtn\" class=\"btn-primary\">选择文件</button>', '<button id=\"selectFileBtn\" class=\"btn-primary file-upload-btn\" aria-label=\"选择Excel文件\" title=\"支持.xlsx, .xls, .xlsm, .xlsb格式\">选择文件</button>' | Set-Content 'function_pages\content\generate_from_template_api.html' -NoNewline"

echo 更新完成！
pause
