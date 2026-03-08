import os
from pathlib import Path

# 定义所有需要更新的HTML文件
html_files = [
    "function_pages/content/generate_from_template_api.html",
    "function_pages/content/image_url_to_image.html",
    "function_pages/content/import_excel_rules.html",
    "function_pages/content/modify_by_rules.html",
    "function_pages/content/remove_blank_content.html",
    "function_pages/content/remove_images.html",
    "function_pages/content/remove_macros.html",
    "function_pages/content/replace_images.html",
    "function_pages/headerfooter/remove_header_footer.html",
    "function_pages/headerfooter/set_header_footer.html",
    "function_pages/conversion/excel_to_other_formats.html",
    "function_pages/extract/extract_content.html",
    "function_pages/extract/extract_images.html",
    "function_pages/property/clear_metadata.html",
    "function_pages/property/modify_metadata.html",
    "function_pages/property/optimize_compress.html",
    "function_pages/merge/split_csv.html",
    "function_pages/merge/split_excel.html",
    "function_pages/watermark/add_watermark_to_images.html",
    "function_pages/watermark/remove_modify_background.html",
    "function_pages/worksheet/delete_replace_sheet.html",
    "function_pages/worksheet/insert_sheet.html",
]

def update_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # 1. 更新文件选择按钮（选择文件）
        if '<button id="selectFileBtn" class="btn-primary">选择文件</button>' in content:
            content = content.replace(
                '<button id="selectFileBtn" class="btn-primary">选择文件</button>',
                '<button id="selectFileBtn" class="btn-primary file-upload-btn" aria-label="选择Excel文件" title="支持.xlsx, .xls, .xlsm, .xlsb格式">选择文件</button>'
            )
        
        # 2. 更新文件夹导入按钮
        if '<button id="importFromFolderBtn" class="btn-secondary">从文件夹中导入文件</button>' in content:
            content = content.replace(
                '<button id="importFromFolderBtn" class="btn-secondary">从文件夹中导入文件</button>',
                '<button id="importFromFolderBtn" class="folder-import-btn" aria-label="从文件夹导入Excel文件" title="支持选择整个文件夹批量导入">从文件夹导入</button>'
            )
        
        # 3. 更新清空列表按钮
        if '<button id="clearListBtn" class="btn-secondary" style="display: none;">清空列表</button>' in content:
            content = content.replace(
                '<button id="clearListBtn" class="btn-secondary" style="display: none;">清空列表</button>',
                '<button id="clearListBtn" class="btn-clear" style="display: none;" aria-label="清空所有已导入的文件" title="此操作将清空所有文件，需确认">清空列表</button>'
            )
        if '<button id="clearListBtn" class="btn-danger" style="display: none;">清空列表</button>' in content:
            content = content.replace(
                '<button id="clearListBtn" class="btn-danger" style="display: none;">清空列表</button>',
                '<button id="clearListBtn" class="btn-clear" style="display: none;" aria-label="清空所有已导入的文件" title="此操作将清空所有文件，需确认">清空列表</button>'
            )
        
        # 4. 更新更多按钮
        if '<button id="moreBtn" class="btn-secondary">更多 ▼</button>' in content:
            content = content.replace(
                '<button id="moreBtn" class="btn-secondary">更多 ▼</button>',
                '<button id="moreBtn" class="dropdown-btn" aria-label="更多操作" aria-expanded="false" aria-haspopup="true">更多</button>'
            )
        
        # 5. 更新过滤按钮（带状态徽章）
        old_filter = '''<button class="btn-filter" style="position: relative;">
                                        过滤
                                        <span id="filterStatus" style="position: absolute; top: -8px; right: -8px; background: #ff4d4f; color: white; font-size: 10px; width: 14px; height: 14px; border-radius: 50%; display: none; text-align: center; line-height: 14px;">1</span>
                                    </button>'''
        new_filter = '''<button class="btn-filter" style="position: relative;" aria-label="过滤文件列表" aria-pressed="false" title="按条件筛选文件">
                                        过滤
                                        <span class="status-badge" aria-hidden="true">1</span>
                                    </button>'''
        if old_filter in content:
            content = content.replace(old_filter, new_filter)
        
        # 6. 更新过滤按钮（不带状态徽章）
        if '<button class="btn-filter">过滤</button>' in content:
            content = content.replace(
                '<button class="btn-filter">过滤</button>',
                '<button class="btn-filter" aria-label="过滤文件列表" aria-pressed="false" title="按条件筛选文件">过滤</button>'
            )
        
        # 7. 更新排序按钮（带状态徽章）
        old_sort = '''<button class="btn-sort" style="position: relative;">
                                        排序
                                        <span id="sortStatus" style="position: absolute; top: -8px; right: -8px; background: #1890ff; color: white; font-size: 10px; width: 14px; height: 14px; border-radius: 50%; display: none; text-align: center; line-height: 14px;">1</span>
                                    </button>'''
        new_sort = '''<button class="btn-sort" style="position: relative;" aria-label="排序文件列表" aria-pressed="false" title="按字段排序文件">
                                        排序
                                        <span class="status-badge" aria-hidden="true">1</span>
                                    </button>'''
        if old_sort in content:
            content = content.replace(old_sort, new_sort)
        
        # 8. 更新排序按钮（不带状态徽章）
        if '<button class="btn-sort">排序</button>' in content:
            content = content.replace(
                '<button class="btn-sort">排序</button>',
                '<button class="btn-sort" aria-label="排序文件列表" aria-pressed="false" title="按字段排序文件">排序</button>'
            )
        
        # 9. 更新下一步按钮
        if '<button id="nextStepBtn" class="btn-next" disabled>下一步</button>' in content:
            content = content.replace(
                '<button id="nextStepBtn" class="btn-next" disabled>下一步</button>',
                '<button id="nextStepBtn" class="btn-next" disabled aria-label="下一步" aria-disabled="true">下一步</button>'
            )
        
        # 10. 更新颜色值 #1890ff -> #4285F4
        content = content.replace('#1890ff', '#4285F4')
        content = content.replace('#40a9ff', '#3958CE')
        content = content.replace('#096dd9', '#2C4FA6')
        
        # 11. 更新圆角值
        content = content.replace('border-radius: 4px', 'border-radius: 8px')
        content = content.replace('border-radius: 6px', 'border-radius: 8px')
        
        # 12. 更新按钮背景色内联样式
        content = content.replace('background: #1890ff', 'background: #4285F4')
        content = content.replace('background-color: #1890ff', 'background-color: #4285F4')
        
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        return False
    except Exception as e:
        print(f"Error processing {file_path}: {e}")
        return False

def main():
    base_path = Path(__file__).parent
    updated_count = 0
    skipped_count = 0
    
    for html_file in html_files:
        file_path = base_path / html_file
        if file_path.exists():
            if update_file(file_path):
                print(f"✓ Updated: {html_file}")
                updated_count += 1
            else:
                print(f"- No changes: {html_file}")
                skipped_count += 1
        else:
            print(f"✗ File not found: {html_file}")
    
    print(f"\nSummary:")
    print(f"  Updated: {updated_count}")
    print(f"  Skipped (no changes): {skipped_count}")
    print(f"  Total files: {len(html_files)}")

if __name__ == "__main__":
    main()
