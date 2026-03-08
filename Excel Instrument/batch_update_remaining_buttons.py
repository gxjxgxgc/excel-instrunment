import re
import os
from pathlib import Path

# 定义所有需要更新的HTML文件
html_files = [
    "function_pages/content/generate_from_template.html",
    "function_pages/content/generate_from_template_api.html",
    "function_pages/content/image_url_to_image.html",
    "function_pages/content/import_excel_rules.html",
    "function_pages/content/modify_by_rules.html",
    "function_pages/content/remove_blank_content.html",
    "function_pages/content/remove_duplicate_rows.html",
    "function_pages/content/remove_formulas.html",
    "function_pages/content/remove_images.html",
    "function_pages/content/remove_macros.html",
    "function_pages/content/replace_images.html",
    "function_pages/headerfooter/remove_header_footer.html",
    "function_pages/headerfooter/set_header_footer.html",
    "function_pages/conversion/excel_to_other_formats.html",
    "function_pages/extract/extract_content.html",
    "function_pages/extract/extract_images.html",
    "function_pages/property/add_remove_protection.html",
    "function_pages/property/clear_metadata.html",
    "function_pages/property/modify_metadata.html",
    "function_pages/property/optimize_compress.html",
    "function_pages/merge/merge_csv.html",
    "function_pages/merge/merge_excel.html",
    "function_pages/merge/split_csv.html",
    "function_pages/merge/split_excel.html",
    "function_pages/watermark/add_watermark.html",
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
        
        # 1. 更新文件选择按钮
        content = re.sub(
            r'<button id="selectFileBtn" class="btn-primary">([^<]+)</button>',
            r'<button id="selectFileBtn" class="btn-primary file-upload-btn" aria-label="选择Excel文件" title="支持.xlsx, .xls, .xlsm, .xlsb格式">\1</button>',
            content
        )
        
        # 2. 更新文件夹导入按钮
        content = re.sub(
            r'<button id="importFromFolderBtn" class="btn-secondary">([^<]+)</button>',
            r'<button id="importFromFolderBtn" class="folder-import-btn" aria-label="从文件夹导入Excel文件" title="支持选择整个文件夹批量导入">\1</button>',
            content
        )
        
        # 3. 更新清空列表按钮
        content = re.sub(
            r'<button id="clearListBtn" class="btn-[^"]*"[^>]*>([^<]+)</button>',
            r'<button id="clearListBtn" class="btn-clear" style="display: none;" aria-label="清空所有已导入的文件" title="此操作将清空所有文件，需确认">\1</button>',
            content
        )
        
        # 4. 更新更多按钮
        content = re.sub(
            r'<button id="moreBtn" class="btn-secondary">([^<]+)</button>',
            r'<button id="moreBtn" class="dropdown-btn" aria-label="更多操作" aria-expanded="false" aria-haspopup="true">\1</button>',
            content
        )
        
        # 5. 更新过滤按钮（带状态徽章）
        content = re.sub(
            r'<button class="btn-filter" style="position: relative;">\s*过滤\s*<span id="filterStatus"[^>]*>1</span>\s*</button>',
            r'<button class="btn-filter" style="position: relative;" aria-label="过滤文件列表" aria-pressed="false" title="按条件筛选文件">\n                                        过滤\n                                        <span class="status-badge" aria-hidden="true">1</span>\n                                    </button>',
            content
        )
        
        # 6. 更新过滤按钮（不带状态徽章）
        content = re.sub(
            r'<button class="btn-filter">([^<]+)</button>',
            r'<button class="btn-filter" aria-label="过滤文件列表" aria-pressed="false" title="按条件筛选文件">\1</button>',
            content
        )
        
        # 7. 更新排序按钮（带状态徽章）
        content = re.sub(
            r'<button class="btn-sort" style="position: relative;">\s*排序\s*<span id="sortStatus"[^>]*>1</span>\s*</button>',
            r'<button class="btn-sort" style="position: relative;" aria-label="排序文件列表" aria-pressed="false" title="按字段排序文件">\n                                        排序\n                                        <span class="status-badge" aria-hidden="true">1</span>\n                                    </button>',
            content
        )
        
        # 8. 更新排序按钮（不带状态徽章）
        content = re.sub(
            r'<button class="btn-sort">([^<]+)</button>',
            r'<button class="btn-sort" aria-label="排序文件列表" aria-pressed="false" title="按字段排序文件">\1</button>',
            content
        )
        
        # 9. 更新下一步按钮
        content = re.sub(
            r'<button id="nextStepBtn" class="btn-next"[^>]*>([^<]+)</button>',
            r'<button id="nextStepBtn" class="btn-next" disabled aria-label="下一步" aria-disabled="true">\1</button>',
            content
        )
        
        # 10. 更新模态框主要操作按钮
        content = re.sub(
            r'<button id="(\w+)" class="btn-primary"[^>]*>([^<]+)</button>',
            r'<button id="\1" class="modal-action-btn primary">\2</button>',
            content
        )
        
        # 11. 更新模态框次要操作按钮
        content = re.sub(
            r'<button id="(\w+)" class="btn-secondary"[^>]*>([^<]+)</button>',
            r'<button id="\1" class="modal-action-btn secondary">\2</button>',
            content
        )
        
        # 12. 更新颜色值 #1890ff -> #4285F4
        content = content.replace('#1890ff', '#4285F4')
        content = content.replace('#40a9ff', '#3958CE')
        content = content.replace('#096dd9', '#2C4FA6')
        
        # 13. 更新圆角值 4px -> 8px
        content = content.replace('border-radius: 4px', 'border-radius: 8px')
        
        # 14. 更新按钮圆角 6px -> 8px
        content = content.replace('border-radius: 6px', 'border-radius: 8px')
        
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
