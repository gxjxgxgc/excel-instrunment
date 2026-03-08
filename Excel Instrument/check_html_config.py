#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查HTML文件中CONFIG使用情况和导入情况
"""
import os
import re
from pathlib import Path

def check_html_files():
    """检查所有HTML文件的CONFIG使用情况"""
    base_dir = Path(r"c:/Users/Administrator/Desktop/Excel Instrument 2.7.10.3 (2) (2)/Excel Instrument")
    function_pages_dir = base_dir / "function_pages"

    results = {
        "uses_config": [],
        "missing_config_import": [],
        "has_config_import": []
    }

    # 遍历所有HTML文件
    for html_file in function_pages_dir.rglob("*.html"):
        try:
            with open(html_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()

            # 检查是否使用CONFIG
            config_usage = re.findall(r'\bCONFIG\.', content)

            if config_usage:
                results["uses_config"].append({
                    "file": str(html_file),
                    "usage_count": len(config_usage),
                    "usages": list(set(config_usage))
                })

                # 检查是否导入了config.js
                config_import = re.search(r'<script[^>]*src=["\'].*config\.js["\']', content)
                if not config_import:
                    results["missing_config_import"].append(str(html_file))
                else:
                    results["has_config_import"].append(str(html_file))

        except Exception as e:
            print(f"读取文件失败 {html_file}: {e}")

    return results

def print_report(results):
    """打印检查报告"""
    print("=" * 80)
    print("HTML文件CONFIG使用情况检查报告")
    print("=" * 80)

    print(f"\n1. 使用CONFIG的文件总数: {len(results['uses_config'])}")
    print(f"2. 缺失config.js导入的文件数: {len(results['missing_config_import'])}")
    print(f"3. 已导入config.js的文件数: {len(results['has_config_import'])}")

    if results["missing_config_import"]:
        print("\n" + "=" * 80)
        print("缺失config.js导入的文件列表：")
        print("=" * 80)
        for file in results["missing_config_import"]:
            # 提取相对路径
            rel_path = file.replace(str(Path.cwd()) + "\\", "")
            print(f"  - {rel_path}")

    if results["uses_config"]:
        print("\n" + "=" * 80)
        print("CONFIG使用详情：")
        print("=" * 80)
        for item in results["uses_config"]:
            rel_path = item["file"].replace(str(Path.cwd()) + "\\", "")
            print(f"\n文件: {rel_path}")
            print(f"  使用次数: {item['usage_count']}")
            print(f"  使用对象: {', '.join(item['usages'])}")

    print("\n" + "=" * 80)
    print("检查完成")
    print("=" * 80)

    return results

if __name__ == "__main__":
    results = check_html_files()
    print_report(results)
