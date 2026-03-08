@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

cd /d "c:\Users\Administrator\Desktop\Excel Instrument 2\Excel Instrument\function_pages"

echo 正在批量更新"下一步"按钮逻辑...
echo.

:: 待处理的文件列表
set files=property\modify_metadata.html property\clear_metadata.html property\add_remove_protection.html merge\split_excel.html merge\split_csv.html merge\merge_excel.html merge\merge_csv.html headerfooter\set_header_footer.html headerfooter\remove_header_footer.html extract\extract_images.html extract\extract_content.html content\remove_macros.html content\remove_images.html content\remove_formulas.html content\remove_duplicate_rows.html content\remove_blank_content.html content\image_url_to_image.html

:: 使用PowerShell进行批量替换
powershell -Command "& {
    $files = @('property\modify_metadata.html', 'property\clear_metadata.html', 'property\add_remove_protection.html', 'merge\split_excel.html', 'merge\split_csv.html', 'merge\merge_excel.html', 'merge\merge_csv.html', 'headerfooter\set_header_footer.html', 'headerfooter\remove_header_footer.html', 'extract\extract_images.html', 'extract\extract_content.html', 'content\remove_macros.html', 'content\remove_images.html', 'content\remove_formulas.html', 'content\remove_duplicate_rows.html', 'content\remove_blank_content.html', 'content\image_url_to_image.html')
    
    $nextStepPattern = @'
            // 下一步按钮事件
            document.getElementById\('nextStepBtn'\).addEventListener\('click', \(\) => \{
                if \(files.length === 0\) \{
                    showNotification\('请先导入Excel文件'\);
                    return;
                \}
                
                // 显示功能控制区域
                document.querySelector\('.function-controls'\).style.display = 'block';
                showNotification\('[^']+');\s*\}\);'
    
    foreach ($file in $files) {
        if (Test-Path $file) {
            $content = Get-Content $file -Raw -Encoding UTF8
            
            # 检查是否已经更新过
            if ($content -match 'Modal.style.display') {
                Write-Host "跳过 $file（已更新）"
                continue
            }
            
            # 查找弹窗ID
            if ($content -match 'id=\"(\w+)Modal\"') {
                $modalId = $matches[1]
                
                # 替换下一步按钮事件
                $newNextStep = @"
            // 下一步按钮事件
            document.getElementById('nextStepBtn').addEventListener('click', () => {
                if (files.length === 0) {
                    showNotification('请先导入Excel文件');
                    return;
                }
                
                // 显示弹窗
                document.getElementById('$modalId').style.display = 'flex';
                
                // 初始化弹窗状态
                document.getElementById('processingStatus').style.display = 'none';
                document.getElementById('resultArea').style.display = 'none';
                document.getElementById('resultContent').innerHTML = '';
                
                // 重置表单
            });"
                
                $content = $content -replace [regex]$nextStepPattern, $newNextStep
                
                Set-Content -Path $file -Value $content -Encoding UTF8
                Write-Host "已处理: $file"
            } else {
                Write-Host "跳过 $file（未找到弹窗ID）"
            }
        } else {
            Write-Host "文件不存在: $file"
        }
    }
    
    Write-Host ''
    Write-Host '批量更新完成！'
}"

echo.
echo 批量更新完成！
echo.
pause
