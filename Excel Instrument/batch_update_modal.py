#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量更新"下一步"按钮为弹窗模式的脚本
"""
import os
import re
from pathlib import Path

# 基础弹窗HTML模板
MODAL_TEMPLATE = '''
    <!-- 功能设置弹窗 -->
    <div id="{modal_id}" style="
        display: none; position: fixed; top: 0; left: 0;
        width: 100%; height: 100%; background: rgba(0,0,0,0.5);
        z-index: 1002; justify-content: center; align-items: center;
    ">
        <div style="background: white; padding: 25px; border-radius: 12px; width: 85%; max-width: {max_width}px; box-shadow: 0 5px 30px rgba(0,0,0,0.3);">
            <h2 style="text-align: center; margin-bottom: 20px; color: #1890ff; font-size: 1.4rem;">{title}</h2>
            
            {content}
            
            <div style="text-align: center; margin-top: 20px; display: flex; justify-content: center; gap: 15px;">
                <button id="executeBtn" class="btn-primary" style="padding: 10px 25px; font-size: 1rem;">
                    开始操作
                </button>
                <button id="cancelBtn" class="btn-secondary" style="padding: 10px 25px; font-size: 1rem;">
                    取消
                </button>
            </div>
            
            <div id="processingStatus" style="
                text-align: center; margin-top: 20px; color: #52c41a; font-weight: 500; 
                display: none; font-size: 0.9rem;"
            >
                <span>正在处理文件... 请稍候</span>
            </div>
            
            <div id="resultArea" style="
                margin-top: 25px; padding: 15px; background: #f6ffed; border-radius: 8px; 
                border-left: 4px solid #52c41a; display: none;"
            >
                <h3 style="margin-bottom: 12px; color: #1890ff;">{result_title}</h3>
                <div id="resultContent" style="max-height: 250px; overflow-y: auto; line-height: 1.5;"></div>
            </div>
        </div>
    </div>
'''

def process_file(filepath):
    """处理单个文件"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已经更新过
    if '功能设置弹窗' in content:
        print(f"跳过 {filepath.name}（已处理）")
        return
    
    # 检查是否有"下一步"按钮
    if 'nextStepBtn' not in content:
        print(f"跳过 {filepath.name}（无下一步按钮）")
        return
    
    # 查找通知弹窗的位置
    notification_pattern = r'    <!-- 通知弹窗（3秒自动消失） -->'
    notification_match = re.search(notification_pattern, content)
    
    if not notification_match:
        print(f"跳过 {filepath.name}（未找到通知弹窗位置）")
        return
    
    # 提取页面标题
    title_match = re.search(r'<title>(.*?)</title>', content)
    if title_match:
        title = title_match.group(1).replace(' - Excel工具箱', '')
    else:
        title = '功能设置'
    
    # 查找function-controls区域
    function_controls_pattern = r'                    <!-- 原有功能控制区域.*?-->.*?<div class="function-controls".*?style="display: none;">.*?</div>\s*</div>'
    function_controls_match = re.search(function_controls_pattern, content, re.DOTALL)
    
    if not function_controls_match:
        print(f"跳过 {filepath.name}（未找到function-controls区域）")
        return
    
    # 提取function-controls的内容
    controls_content = function_controls_match.group(0)
    
    # 提取标题和内容
    h3_match = re.search(r'<h3>(.*?)</h3>', controls_content)
    result_title = h3_match.group(1) if h3_match else '操作结果'
    
    # 移除外层包装，保留内容
    content_clean = re.sub(r'<div class="function-controls".*?>', '<div class="watermark-config-section" style="margin-bottom: 20px;">', controls_content)
    content_clean = re.sub(r'</div>\s*</div>$', '', content_clean)
    
    # 创建弹窗HTML
    modal_html = MODAL_TEMPLATE.format(
        modal_id='settingsModal',
        max_width='600',
        title=title,
        content=content_clean,
        result_title=result_title
    )
    
    # 在通知弹窗前插入弹窗
    new_content = content[:notification_match.start()] + modal_html + '\n' + content[notification_match.start():]
    
    # 替换旧的function-controls区域
    new_content = re.sub(
        r'                    <!-- 原有功能控制区域.*?-->.*?</div>\s*</div>',
        '                    <!-- 原有功能控制区域已替换为弹窗模式 -->',
        new_content,
        flags=re.DOTALL
    )
    
    # 写回文件
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"已处理: {filepath.name}")

def main():
    """主函数"""
    base_dir = Path(r'c:\Users\Administrator\Desktop\Excel Instrument 2\Excel Instrument\function_pages')
    
    # 需要处理的文件列表（排除已处理的）
    files_to_process = [
        # watermark
        'watermark/add_watermark_to_images.html',
        'watermark/remove_modify_background.html',
        # property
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
        # conversion
        'conversion/excel_to_other_formats.html',
        # content (排除 modify_by_rules.html 和 import_excel_rules.html)
        'content/replace_images.html',
        'content/remove_macros.html',
        'content/remove_images.html',
        'content/remove_formulas.html',
        'content/remove_duplicate_rows.html',
        'content/remove_blank_content.html',
        'content/image_url_to_image.html',
    ]
    
    for file_path in files_to_process:
        filepath = base_dir / file_path
        if filepath.exists():
            try:
                process_file(filepath)
            except Exception as e:
                print(f"处理 {file_path} 时出错: {e}")
        else:
            print(f"文件不存在: {filepath}")
    
    print("\n处理完成！")

if __name__ == '__main__':
    main()
