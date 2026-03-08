#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量更新JavaScript逻辑以使用弹窗模式
"""
import os
import re
from pathlib import Path

def update_javascript_logic(filepath):
    """更新JavaScript逻辑"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已经更新过
    if 'Modal.style.display' in content:
        print(f"跳过 {filepath.name}（JavaScript已更新）")
        return
    
    # 查找弹窗ID
    modal_match = re.search(r'id="(\w+)Modal"', content)
    if not modal_match:
        print(f"跳过 {filepath.name}（未找到弹窗ID）")
        return
    
    modal_id = modal_match.group(1)
    
    # 更新"下一步"按钮事件
    old_next_step_pattern = r'''(// 下一步按钮事件
            document\.getElementById\('nextStepBtn'\)\.addEventListener\('click', \(\) => \{
                if \(files\.length === 0\) \{
                    showNotification\('请先导入Excel文件'\);
                    return;
                \}
                
                // 显示功能控制区域
                document\.querySelector\('\.function-controls'\)\.style\.display = 'block';
                showNotification\('[^']+');\s*\});)'''
    
    new_next_step = f'''// 下一步按钮事件
            document.getElementById('nextStepBtn').addEventListener('click', () => {{
                if (files.length === 0) {{
                    showNotification('请先导入Excel文件');
                    return;
                }}
                
                // 显示弹窗
                document.getElementById('{modal_id}Modal').style.display = 'flex';
                
                // 初始化弹窗状态
                document.getElementById('processingStatus').style.display = 'none';
                document.getElementById('resultArea').style.display = 'none';
                document.getElementById('resultContent').innerHTML = '';
                
                // 重置表单（根据功能需要手动调整）
            }});'''
    
    content = re.sub(old_next_step_pattern, new_next_step, content, flags=re.DOTALL)
    
    # 添加取消按钮事件（在confirmNo事件之后）
    cancel_event = f'''
            // 取消按钮 - 关闭弹窗
            document.getElementById('cancelBtn').addEventListener('click', () => {{
                document.getElementById('{modal_id}Modal').style.display = 'none';
            }});

            // 下一步按钮事件'''
    
    confirm_no_pattern = r"(document\.getElementById\('confirmNo'\)\.addEventListener\('click', \(\) => \{\s*document\.getElementById\('confirmModal'\)\.style\.display = 'none';\s*\}\);)\s*(// 下一步按钮事件)"
    
    content = re.sub(confirm_no_pattern, cancel_event, content)
    
    # 更新resultArea为resultContent（在执行按钮事件中）
    # 查找resultArea.innerHTML并更新
    result_area_pattern = r'(const resultArea = document\.getElementById\([\'"]resultArea[\'"]\);)'
    
    def replace_result_area(match):
        # 检查是否已有resultContent定义
        result_content_def = re.search(r"const resultContent = document\.getElementById\([\'\"]resultContent[\'\"]\);", match.group(0)[:100] + '\n' + content[match.end():match.end()+500] if match.end() + 500 < len(content) else '')
        if result_content_def:
            return match.group(0) + '\n                const resultContent = document.getElementById(\'resultContent\');'
        return match.group(0) + '\n                const resultContent = document.getElementById(\'resultContent\');'
    
    content = re.sub(result_area_pattern, replace_result_area, content)
    
    # 写回文件
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"已更新JavaScript: {filepath.name}")

def main():
    """主函数"""
    base_dir = Path(r'c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument\function_pages')
    
    # 需要更新的文件列表（排除已完成处理的）
    files_to_update = [
        # property (HTML已通过脚本完成)
        'property/optimize_compress.html',
        'property/modify_metadata.html',
        'property/clear_metadata.html',
        'property/add_remove_protection.html',
        # merge
        'merge/split_excel.html',
        'merge/split_csv.html',
        'merge/merge_excel.html',
        'merge/merge_csv.html',
        # headerfooter
        'headerfooter/set_header_footer.html',
        'headerfooter/remove_header_footer.html',
        # extract
        'extract/extract_images.html',
        'extract/extract_content.html',
        # content
        'content/remove_macros.html',
        'content/remove_images.html',
        'content/remove_formulas.html',
        'content/remove_duplicate_rows.html',
        'content/remove_blank_content.html',
        'content/image_url_to_image.html',
    ]
    
    for file_path in files_to_update:
        filepath = base_dir / file_path
        if filepath.exists():
            try:
                update_javascript_logic(filepath)
            except Exception as e:
                print(f"处理 {file_path} 时出错: {e}")
        else:
            print(f"文件不存在: {filepath}")
    
    print("\nJavaScript更新完成！")

if __name__ == '__main__':
    main()
