"""
批量更新中优先级和低优先级页面按钮样式
"""
import os
import re
from pathlib import Path

BASE_DIR = r'c:/Users/Administrator/Desktop/Excel Instrument 2.7.10.3 (2)/Excel Instrument/function_pages'

MEDIUM_PRIORITY = [
    'content/image_url_to_image.html',
    'content/import_excel_rules.html',
    'content/remove_blank_content.html',
    'content/remove_formulas.html',
    'content/remove_images.html',
    'content/remove_macros.html',
    'content/replace_images.html',
    'conversion/excel_to_other_formats.html',
    'extract/extract_content.html',
    'extract/extract_images.html',
    'headerfooter/remove_header_footer.html',
    'headerfooter/set_header_footer.html',
    'property/clear_metadata.html',
    'property/modify_metadata.html',
    'property/optimize_compress.html',
    'watermark/add_watermark_to_images.html',
    'watermark/remove_modify_background.html',
    'worksheet/delete_replace_sheet.html',
    'worksheet/insert_sheet.html',
]

def update_button_aria(html_content):
    """为按钮添加ARIA标签和类名"""

    # 1. 选择文件按钮
    html_content = re.sub(
        r'(<button id="selectFileBtn" class="btn-primary)([^>]*)(>选择文件</button>)',
        r'\1 file-upload-btn"\2 aria-label="选择Excel文件" title="支持.xlsx, .xls, .xlsm, .xlsb格式"\3',
        html_content
    )

    # 2. 文件夹导入按钮
    html_content = re.sub(
        r'(<button id="importFromFolderBtn" class="btn-secondary)([^>]*)(>.*?</button>)',
        r'\1 folder-import-btn"\2 aria-label="从文件夹导入Excel文件" title="支持选择整个文件夹批量导入"\3',
        html_content
    )

    # 3. 清空列表按钮
    html_content = re.sub(
        r'(<button id="clearListBtn" class="btn-secondary)([^>]*)(>清空列表</button>)',
        r'\1 btn-clear"\2 aria-label="清空所有已导入的文件" title="此操作将清空所有文件，需确认"\3',
        html_content
    )

    # 4. 更多按钮
    html_content = re.sub(
        r'(<button id="moreBtn" class="btn-secondary)([^>]*)(>更多 ▼</button>)',
        r'\1 dropdown-btn"\2 aria-label="更多操作" aria-expanded="false" aria-haspopup="true"\3',
        html_content
    )

    # 5. 过滤按钮
    html_content = re.sub(
        r'(<button class="btn-filter")([^>]*)(>过滤)(</button>)',
        r'\1\2 aria-label="过滤文件列表" aria-pressed="false" title="按条件筛选文件"\3\4',
        html_content
    )

    # 6. 排序按钮
    html_content = re.sub(
        r'(<button class="btn-sort")([^>]*)(>排序)(</button>)',
        r'\1\2 aria-label="排序文件列表" aria-pressed="false" title="按字段排序文件"\3\4',
        html_content
    )

    # 7. 下一步按钮（禁用状态）
    html_content = re.sub(
        r'(<button id="nextStepBtn" class="btn-next" disabled)(>)(下一步)(</button>)',
        r'\1 aria-label="下一步：设置操作参数" aria-disabled="true"\2\3',
        html_content
    )

    # 8. 下一步按钮（正常状态）
    html_content = re.sub(
        r'(<button id="nextStepBtn" class="btn-next")([^>]*>)(下一步)(</button>)',
        r'\1 aria-label="下一步：设置操作参数"\2\3',
        html_content
    )

    return html_content

def update_modal_buttons(html_content):
    """更新弹窗按钮样式"""
    
    # 主要操作按钮
    html_content = re.sub(
        r'(<button[^>]*class="btn-primary"[^>]*style="[^"]*padding:\s*10px\s*25px;[^"]*")',
        r'\1 class="modal-action-btn primary"',
        html_content
    )
    
    # 次要操作按钮
    html_content = re.sub(
        r'(<button[^>]*class="btn-secondary"[^>]*style="[^"]*padding:\s*10px\s*25px;[^"]*")',
        r'\1 class="modal-action-btn secondary"',
        html_content
    )
    
    return html_content

def update_status_badges(html_content):
    """更新状态徽章样式"""
    # 将内联样式状态徽章替换为CSS类
    html_content = re.sub(
        r'<span id="filterStatus"[^>]*style="[^"]*position:\s*absolute;\s*top:\s*-8px;\s*right:\s*-8px;\s*background:\s*#ff4d4f;\s*color:\s*white;\s*font-size:\s*10px;\s*width:\s*14px;\s*height:\s*14px;\s*border-radius:\s*50%;\s*display:\s*none;\s*text-align:\s*center;\s*line-height:\s*14px;">1</span>',
        r'<span class="status-badge" aria-hidden="true">1</span>',
        html_content
    )
    
    html_content = re.sub(
        r'<span id="sortStatus"[^>]*style="[^"]*position:\s*absolute;\s*top:\s*-8px;\s*right:\s*-8px;\s*background:\s*#1890ff;\s*color:\s*white;\s*font-size:\s*10px;\s*width:\s*14px;\s*height:\s*14px;\s*border-radius:\s*50%;\s*display:\s*none;\s*text-align:\s*center;\s*line-height:\s*14px;">1</span>',
        r'<span class="status-badge" aria-hidden="true">1</span>',
        html_content
    )
    
    return html_content

def process_file(filepath):
    """处理单个文件"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # 应用所有更新
        content = update_button_aria(content)
        content = update_modal_buttons(content)
        content = update_status_badges(content)
        
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        return False
    except Exception as e:
        print(f"  错误处理 {filepath}: {e}")
        return False

def main():
    print("=" * 60)
    print("批量更新按钮样式 - 中低优先级页面")
    print("=" * 60)
    
    all_pages = MEDIUM_PRIORITY
    updated_count = 0
    total_count = 0
    
    for page in all_pages:
        filepath = os.path.join(BASE_DIR, page)
        if os.path.exists(filepath):
            total_count += 1
            if process_file(filepath):
                print(f"✓ 已更新: {page}")
                updated_count += 1
            else:
                print(f"  无需更新: {page}")
        else:
            print(f"⚠ 文件不存在: {page}")
    
    print("=" * 60)
    print(f"总计处理: {total_count} 个文件")
    print(f"已更新: {updated_count} 个文件")
    print(f"无需更新: {total_count - updated_count} 个文件")
    print("=" * 60)

if __name__ == '__main__':
    main()
