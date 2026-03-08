#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import re

# 要更新的文件列表（不包括import_excel_rules.html）
filesToUpdate = [
    # content目录 - 已更新的文件不包含
    'function_pages/content/remove_images.html',
    'function_pages/content/remove_macros.html',
    'function_pages/content/replace_images.html',

    # conversion目录
    'function_pages/conversion/excel_to_other_formats.html',

    # extract目录
    'function_pages/extract/extract_content.html',
    'function_pages/extract/extract_images.html',

    # headerfooter目录
    'function_pages/headerfooter/remove_header_footer.html',
    'function_pages/headerfooter/set_header_footer.html',

    # merge目录
    'function_pages/merge/merge_csv.html',
    'function_pages/merge/merge_excel.html',
    'function_pages/merge/split_csv.html',
    'function_pages/merge/split_excel.html',

    # property目录
    'function_pages/property/add_remove_protection.html',
    'function_pages/property/clear_metadata.html',
    'function_pages/property/modify_metadata.html',
    'function_pages/property/optimize_compress.html',

    # watermark目录
    'function_pages/watermark/add_watermark.html',
    'function_pages/watermark/add_watermark_to_images.html',
    'function_pages/watermark/remove_modify_background.html',

    # worksheet目录
    'function_pages/worksheet/delete_replace_sheet.html',
    'function_pages/worksheet/insert_sheet.html'
]

# 新的"更多"菜单功能代码
newMenuCode = '''            // 更多菜单功能

            // 1. 从文件中读取路径并导入
            document.getElementById('readPathFromFile').addEventListener('click', function(e) {
                e.preventDefault();

                const fileInput = document.createElement('input');
                fileInput.type = 'file';
                fileInput.accept = '.txt'; // 只允许选择文本文件
                fileInput.onchange = async (e) => {
                    const file = e.target.files[0];
                    if (!file) return;

                    try {
                        // 读取文件内容
                        const text = await file.text();
                        const paths = text.split('\\n').map(line => line.trim()).filter(path => path);

                        if (paths.length === 0) {
                            showNotification('文件中没有找到有效路径');
                            return;
                        }

                        // 验证并处理每个路径
                        let validCount = 0;
                        for (const path of paths) {
                            if (!path) continue;

                            // 提取文件名和扩展名
                            const fileName = path.split(/[/\\\\]/).pop();
                            const ext = fileName.split('.').pop()?.toLowerCase();

                            // 验证扩展名
                            const validExtensions = ['xlsx', 'xls', 'xlsm', 'xlsb'];
                            if (!ext || !validExtensions.includes(ext)) {
                                console.warn(`跳过无效文件类型: ${fileName}`);
                                continue;
                            }

                            // 模拟文件对象（实际应用中需要真实的文件访问）
                            try {
                                const mockFile = new File([''], fileName);
                                const fileUrl = URL.createObjectURL(mockFile);

                                files.push({
                                    file: mockFile,
                                    name: fileName,
                                    path: path,
                                    ext: ext,
                                    created: new Date().toLocaleString(),
                                    size: 0
                                });
                                validCount++;
                            } catch (error) {
                                console.error(`处理路径失败: ${path}`, error);
                            }
                        }

                        if (validCount > 0) {
                            renderFileList();
                            document.getElementById('clearListBtn').style.display = 'inline-block';
                            document.getElementById('nextStepBtn').disabled = false;
                            showNotification(`成功从文件导入 ${validCount} 个路径`);
                        } else {
                            showNotification('未找到有效的Excel文件路径');
                        }

                    } catch (error) {
                        console.error('读取文件失败:', error);
                        showNotification('读取路径文件失败，请检查文件格式');
                    }
                };
                fileInput.click();
            });

            // 2. 从系统剪贴板中自动导入路径
            document.getElementById('importFromClipboard').addEventListener('click', async function(e) {
                e.preventDefault();

                try {
                    // 读取剪贴板文本
                    const text = await navigator.clipboard.readText();
                    if (!text) {
                        showNotification('剪贴板无有效内容');
                        return;
                    }

                    const paths = text.split('\\n').map(line => line.trim()).filter(path => path);
                    let validCount = 0;

                    // 验证并添加文件
                    for (const path of paths) {
                        if (!path) continue;

                        // 提取文件名和扩展名
                        const fileName = path.split(/[/\\\\]/).pop();
                        const ext = fileName.split('.').pop()?.toLowerCase();

                        // 验证扩展名
                        const validExtensions = ['xlsx', 'xls', 'xlsm', 'xlsb'];
                        if (!ext || !validExtensions.includes(ext)) {
                            console.warn(`跳过无效文件类型: ${fileName}`);
                            continue;
                        }

                        try {
                            const mockFile = new File([''], fileName);
                            const fileUrl = URL.createObjectURL(mockFile);

                            files.push({
                                file: mockFile,
                                name: fileName,
                                path: path,
                                ext: ext,
                                created: new Date().toLocaleString(),
                                size: 0
                            });
                            validCount++;
                        } catch (error) {
                            console.error(`无效路径: ${path}`, error);
                        }
                    }

                    if (validCount > 0) {
                        renderFileList();
                        document.getElementById('clearListBtn').style.display = 'inline-block';
                        document.getElementById('nextStepBtn').disabled = false;
                        showNotification(`成功从剪贴板导入 ${validCount} 个路径`);
                    } else {
                        showNotification('未找到有效的Excel文件路径');
                    }

                } catch (error) {
                    showNotification('无法访问剪贴板，请手动复制路径');
                    console.error('剪贴板访问失败:', error);
                }
            });

            // 3. 导出列表
            document.getElementById('exportList').addEventListener('click', function(e) {
                e.preventDefault();

                if (files.length === 0) {
                    showNotification('没有任何数据需要导出');
                    return;
                }

                try {
                    // 创建Excel工作簿
                    const workbook = XLSX.utils.book_new();

                    // 创建表头
                    const headers = ["序号", "文件名", "路径", "扩展名", "创建时间", "文件大小"];
                    const data = [headers];

                    // 将每个文件的信息写入行
                    files.forEach((file, index) => {
                        data.push([
                            index + 1,
                            file.name,
                            file.path || file.name,
                            file.ext,
                            file.created,
                            file.size || 0
                        ]);
                    });

                    // 创建工作表
                    const worksheet = XLSX.utils.aoa_to_sheet(data);
                    XLSX.utils.book_append_sheet(workbook, worksheet, "文件列表");

                    // 导出Excel文件
                    XLSX.writeFile(workbook, "文件列表.xlsx");
                    showNotification(`已导出 ${files.length} 个文件到 文件列表.xlsx`);

                } catch (error) {
                    console.error('导出失败:', error);
                    showNotification('导出失败，请重试');
                }
            });'''

# 旧代码模式（简化匹配）
oldMenuPattern = r'''            // 更多菜单功能
            document\.getElementById\('readPathFromFile'\)\.addEventListener\('click', function\(e\) \{
                e\.preventDefault\(\);
                showNotification\('从文件中读取路径并导入功能'\);
            \}\);
            
            document\.getElementById\('importFromClipboard'\)\.addEventListener\('click', function\(e\) \{
                e\.preventDefault\(\);
                showNotification\('从系统剪辑版中自动导入路径功能'\);
            \}\);
            
            document\.getElementById\('exportList'\)\.addEventListener\('click', function\(e\) \{
                e\.preventDefault\(\);
                showNotification\('导出列表功能'\);
            \}\);'''

# 获取当前脚本目录
script_dir = os.path.dirname(os.path.abspath(__file__))

# 更新文件
updated_count = 0
skipped_count = 0

for filePath in filesToUpdate:
    fullPath = os.path.join(script_dir, filePath)
    
    if not os.path.exists(fullPath):
        print(f"❌ 文件不存在: {fullPath}")
        continue
    
    print(f"📄 正在处理: {filePath}")
    
    try:
        with open(fullPath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否需要更新
        if '从文件中读取路径并导入功能' in content:
            # 替换旧代码
            content = re.sub(oldMenuPattern, newMenuCode.strip(), content, flags=re.MULTILINE | re.DOTALL)
            
            # 写回文件
            with open(fullPath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ 已更新: {filePath}")
            updated_count += 1
        else:
            print(f"⏭️  跳过（已经是新版本）: {filePath}")
            skipped_count += 1
            
    except Exception as e:
        print(f"❌ 处理文件出错 {filePath}: {str(e)}")

print(f"\n{'='*60}")
print(f"批量更新完成！")
print(f"更新: {updated_count} 个文件")
print(f"跳过: {skipped_count} 个文件")
print(f"{'='*60}")
