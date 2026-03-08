#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复剩余的JavaScript弹窗逻辑
使用更简单的方法：直接替换整个"下一步"按钮事件
"""

import os
import re
from pathlib import Path

def find_modal_id(content):
    """查找弹窗ID"""
    # 查找id="xxxModal"模式
    modal_match = re.search(r'id="(\w+)Modal"', content)
    if modal_match:
        return modal_match.group(1)
    
    # 如果没有找到，尝试从页面标题推断
    title_match = re.search(r'<title>(.*?)</title>', content)
    if title_match:
        title = title_match.group(1)
        # 提取第一个单词或中文词作为功能名
        if ' - ' in title:
            func_name = title.split(' - ')[0].strip()
            # 如果是中文，转换为拼音或使用简单英文
            if re.search(r'[\u4e00-\u9fff]', func_name):
                # 简单映射常见功能
                mapping = {
                    'Excel拆分成多个文件': 'split',
                    'CSV拆分成多个文件': 'split',
                    'Excel合并': 'merge', 
                    'CSV合并': 'merge',
                    'Excel设置页眉页脚': 'headerfooter',
                    'Excel移除页眉页脚': 'headerfooter',
                    '提取Excel图片': 'extract',
                    '提取Excel内容': 'extract',
                    '移除Excel宏': 'remove',
                    '移除Excel图片': 'remove',
                    '移除Excel公式': 'remove',
                    '移除Excel重复行': 'remove',
                    '移除Excel空白内容': 'remove',
                    'URL转图片': 'image'
                }
                for key, value in mapping.items():
                    if key in func_name:
                        return value
                return 'settings'
            else:
                # 英文标题，取第一个单词小写
                return func_name.lower().split()[0]
    return 'settings'

def update_javascript(filepath):
    """更新JavaScript逻辑"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已经更新过
    if '// 显示弹窗' in content and 'document.getElementById' in content:
        # 检查是否有正确的弹窗显示逻辑
        if re.search(r'document\.getElementById\(\'[^\']+Modal\'\)\.style\.display\s*=\s*[\'"]flex[\'"]', content):
            print(f"跳过 {filepath.name}（JavaScript已更新）")
            return
    
    # 查找弹窗ID
    modal_id = find_modal_id(content)
    print(f"处理 {filepath.name}，弹窗ID: {modal_id}Modal")
    
    # 查找原始的下一步按钮事件
    # 寻找包含document.querySelector('.function-controls')的模式
    old_pattern = r'(//\s*下一步按钮事件[\s\S]*?document\.getElementById\(\'nextStepBtn\'\)\.addEventListener\(\'click\',\s*\(\)\s*=>\s*\{[\s\S]*?//\s*显示功能控制区域[\s\S]*?document\.querySelector\(\'\.function-controls\'\)\.style\.display\s*=\s*[\'"]block[\'"][\s\S]*?\}\);)'
    
    match = re.search(old_pattern, content)
    if match:
        old_code = match.group(1)
        
        # 创建新的代码
        new_code = f'''// 下一步按钮事件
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
        
        # 替换
        content = content.replace(old_code, new_code)
        print(f"  已替换下一步按钮事件")
    else:
        print(f"  警告：未找到原始的下一步按钮事件模式")
        # 尝试其他模式
        # 查找包含nextStepBtn的任何事件监听器
        nextstep_pattern = r'(document\.getElementById\(\'nextStepBtn\'\)\.addEventListener\(\'click\',[\s\S]*?\}\);)'
        match2 = re.search(nextstep_pattern, content)
        if match2:
            old_code2 = match2.group(1)
            # 检查是否已经是弹窗模式
            if 'Modal' in old_code2 and 'style.display' in old_code2:
                print(f"  已经是弹窗模式，跳过")
                return
            
            # 替换为新的弹窗模式
            new_code = f'''// 下一步按钮事件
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
            
            content = content.replace(old_code2, new_code)
            print(f"  已替换下一步按钮事件（简化模式）")
        else:
            print(f"  错误：无法找到nextStepBtn事件，跳过")
            return
    
    # 确保有取消按钮事件
    cancel_pattern = r'document\.getElementById\(\'cancelBtn\'\)\.addEventListener\(\'click\''
    if not re.search(cancel_pattern, content):
        # 在confirmNo事件后添加取消按钮事件
        confirm_no_pattern = r'(document\.getElementById\(\'confirmNo\'\)\.addEventListener\(\'click\',[\s\S]*?\}\);\s*)(//\s*下一步按钮事件)'
        match3 = re.search(confirm_no_pattern, content)
        if match3:
            before = match3.group(1)
            after = match3.group(2)
            cancel_code = f'''
            // 取消按钮 - 关闭弹窗
            document.getElementById('cancelBtn').addEventListener('click', () => {{
                document.getElementById('{modal_id}Modal').style.display = 'none';
            }});

            {after}'''
            
            content = content.replace(match3.group(0), before + cancel_code)
            print(f"  已添加取消按钮事件")
    
    # 写回文件
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"  完成: {filepath.name}")

def main():
    """主函数"""
    base_dir = Path(r'c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument\function_pages')
    
    # 需要处理的文件（根据错误列表）
    files_to_process = [
        # property
        'property/optimize_compress.html',
        'property/modify_metadata.html',
        'property/clear_metadata.html',
        # merge
        'merge/split_excel.html',
        'merge/split_csv.html',
        'merge/merge_excel.html',
        'merge/merge_csv.html',
        # headerfooter
        'headerfooter/set_header_footer.html',
        # content
        'content/remove_duplicate_rows.html',
        'content/image_url_to_image.html',
        # 特殊文件
        'conversion/excel_to_other_formats.html',
        'content/replace_images.html',
    ]
    
    # 额外检查：确保这些文件存在
    for file_path in files_to_process:
        filepath = base_dir / file_path
        if not filepath.exists():
            print(f"文件不存在: {filepath}")
            # 尝试在其他目录查找
            alt_path = Path(r'c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument') / file_path
            if alt_path.exists():
                filepath = alt_path
                print(f"  在备用位置找到: {filepath}")
            else:
                continue
        
        try:
            update_javascript(filepath)
        except Exception as e:
            print(f"处理 {file_path} 时出错: {e}")
    
    print("\n处理完成！")

if __name__ == '__main__':
    main()