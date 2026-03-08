"""
批量更新所有功能页面按钮样式
将按钮样式统一为新的设计规范：主色调#4285F4，圆角8px，添加ARIA标签等
"""
import os
import re
from pathlib import Path

# 基础目录
BASE_DIR = r'c:/Users/Administrator/Desktop/Excel Instrument 2.7.10.3 (2)/Excel Instrument/function_pages'

# 需要更新的页面列表（从清单中提取）
HIGH_PRIORITY = [
    'content/generate_from_template.html',
    'content/generate_from_template_api.html',
    'content/remove_duplicate_rows.html',
    'merge/merge_csv.html',
    'merge/merge_excel.html',
    'property/add_remove_protection.html',
    'watermark/add_watermark.html',
]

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
]

LOW_PRIORITY = [
    'merge/split_csv.html',
    'merge/split_excel.html',
    'worksheet/insert_sheet.html',
]

ALL_PAGES = HIGH_PRIORITY + MEDIUM_PRIORITY + LOW_PRIORITY

def update_button_styles(html_content):
    """更新HTML中的按钮样式"""

    # 1. 更新颜色值 #1890ff -> #4285F4
    html_content = re.sub(r'#1890ff', '#4285F4', html_content)
    html_content = re.sub(r'#40a9ff', '#3958CE', html_content)
    html_content = re.sub(r'#096dd9', '#2C4FA6', html_content)

    # 2. 为选择文件按钮添加 file-upload-btn 类和 ARIA 标签
    html_content = re.sub(
        r'(<button id="selectFileBtn" class="btn-primary")(>选择文件</button>)',
        r'\1 file-upload-btn" aria-label="选择Excel文件" title="支持.xlsx, .xls, .xlsm, .xlsb格式"\2',
        html_content
    )

    # 3. 为文件夹导入按钮添加 folder-import-btn 类和 ARIA 标签
    html_content = re.sub(
        r'(<button id="importFromFolderBtn" class="btn-secondary")(>.*?</button>)',
        r'\1 folder-import-btn" aria-label="从文件夹导入Excel文件" title="支持选择整个文件夹批量导入"\2',
        html_content
    )

    # 4. 为清空列表按钮添加 btn-clear 类和 ARIA 标签
    html_content = re.sub(
        r'(<button id="clearListBtn" class="(?:btn-secondary|btn-danger)")(>清空列表</button>)',
        r'\1 btn-clear" aria-label="清空所有已导入的文件" title="此操作将清空所有文件，需确认"\2',
        html_content
    )

    # 5. 为更多按钮添加 dropdown-btn 类和 ARIA 标签
    html_content = re.sub(
        r'(<button id="moreBtn" class="btn-secondary")(>更多 ▼</button>)',
        r'\1 dropdown-btn" aria-label="更多操作" aria-expanded="false" aria-haspopup="true"\2',
        html_content
    )

    # 6. 为过滤按钮添加 ARIA 标签
    html_content = re.sub(
        r'(<button class="btn-filter"[^>]*)(>过滤.*?</button>)',
        r'\1 aria-label="过滤文件列表" aria-pressed="false" title="按条件筛选文件"\2',
        html_content
    )

    # 7. 为排序按钮添加 ARIA 标签
    html_content = re.sub(
        r'(<button class="btn-sort"[^>]*)(>排序.*?</button>)',
        r'\1 aria-label="排序文件列表" aria-pressed="false" title="按字段排序文件"\2',
        html_content
    )

    # 8. 为下一步按钮添加 ARIA 标签
    html_content = re.sub(
        r'(<button id="nextStepBtn" class="btn-next"( disabled)?>下一步</button>)',
        r'\1\2 aria-label="下一步：设置操作参数" aria-disabled="true" aria-disabled="true"\3',
        html_content
    )
    html_content = re.sub(
        r'(<button id="nextStepBtn" class="btn-next"( disabled?)>)(下一步)(</button>)',
        r'\1\2 aria-label="下一步：设置操作参数" aria-disabled="false"\3',
        html_content
    )

    # 9. 更新弹窗操作按钮样式
    # 主要操作按钮
    html_content = re.sub(
        r'(<button[^>]*class="[^"]*btn-primary[^"]*"[^>]*style="[^"]*padding:\s*10px\s*25px;[^"]*")',
        r'\1 class="modal-action-btn primary"',
        html_content
    )

    # 次要操作按钮（取消）
    html_content = re.sub(
        r'(<button[^>]*class="[^"]*btn-secondary[^"]*"[^>]*style="[^"]*padding:\s*10px\s*25px;[^"]*")',
        r'\1 class="modal-action-btn secondary"',
        html_content
    )

    return html_content

def update_color_in_css(html_content):
    """更新内联CSS中的颜色值"""
    # 更新蓝色系颜色
    html_content = re.sub(r'background[^:]*#[^;]*#1890ff[^;]*;', 'background: #4285F4;', html_content)
    html_content = re.sub(r'background[^:]*#[^;]*#40a9ff[^;]*;', 'background: #3958CE;', html_content)
    html_content = re.sub(r'color[^:]*#[^;]*#1890ff[^;]*;', 'color: #4285F4;', html_content)
    html_content = re.sub(r'border[^:]*#[^;]*#1890ff[^;]*;', 'border-color: #4285F4;', html_content)

    return html_content

def process_file(filepath):
    """处理单个HTML文件"""
    try:
        # 读取文件
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        original_content = content

        # 应用更新
        content = update_button_styles(content)
        content = update_color_in_css(content)

        # 如果内容有变化，写入文件
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✓ 已更新: {filepath}")
            return True
        else:
            print(f"  无需更新: {filepath}")
            return False
    except Exception as e:
        print(f"✗ 错误处理 {filepath}: {e}")
        return False

def main():
    """主函数"""
    print("=" * 60)
    print("批量更新按钮样式 - Excel工具箱")
    print("=" * 60)

    updated_count = 0
    total_count = 0

    # 遍历所有页面
    for page in ALL_PAGES:
        filepath = os.path.join(BASE_DIR, page)
        if os.path.exists(filepath):
            total_count += 1
            if process_file(filepath):
                updated_count += 1
        else:
            print(f"⚠ 文件不存在: {filepath}")

    print("=" * 60)
    print(f"总计处理: {total_count} 个文件")
    print(f"已更新: {updated_count} 个文件")
    print(f"无需更新: {total_count - updated_count} 个文件")
    print("=" * 60)

if __name__ == '__main__':
    main()
