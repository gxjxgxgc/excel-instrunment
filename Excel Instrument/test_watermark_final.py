#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
最终水印功能测试 - 验证server.py修复
"""

import os
import sys
import openpyxl

# 导入server.py中的函数
from server import text_to_watermark_image_fixed, insert_watermark_to_excel

print("=" * 60)
print("水印功能最终测试")
print("=" * 60)

# 测试1：水印图片生成
print("\n[测试1] 水印图片生成")
test_cases = [
    ("TEST", "纯英文"),
    ("测试", "纯中文"),
    ("Excel水印2025", "混合文字"),
]

for text, desc in test_cases:
    print(f"\n测试: {desc}")
    print(f"文字: {text}")

    try:
        data = text_to_watermark_image_fixed(text)
        print(f"  生成数据: {len(data)}字节")

        # 验证PNG文件头
        if data.startswith(b'\x89PNG\r\n\x1a\n'):
            print(f"  ✅ PNG格式有效")
        else:
            print(f"  ❌ PNG格式无效 - 文件头: {data[:8].hex()}")

    except Exception as e:
        print(f"  ❌ 失败: {e}")

# 测试2：创建测试Excel文件
print("\n[测试2] 创建测试Excel文件")
test_file = "test_watermark_final.xlsx"

try:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "测试工作表"
    ws['A1'] = "测试数据"
    ws['A2'] = "Excel水印功能"
    wb.save(test_file)
    print(f"✅ 创建测试文件: {test_file}")
except Exception as e:
    print(f"❌ 创建失败: {e}")
    sys.exit(1)

# 测试3：插入水印
print("\n[测试3] 插入水印")
try:
    wb = openpyxl.load_workbook(test_file)
    watermark_data = text_to_watermark_image_fixed("机密文件")

    # 插入水印
    insert_watermark_to_excel(wb, watermark_data, position='diagonal', opacity=0.3)

    output_file = "test_watermark_output.xlsx"
    wb.save(output_file)
    print(f"✅ 水印插入成功: {output_file}")
except Exception as e:
    print(f"❌ 插入失败: {e}")

# 测试4：批量测试
print("\n[测试4] 批量生成测试")
batch_tests = ["TEST", "测试", "机密", "DRAFT", "草稿"]
success_count = 0

for text in batch_tests:
    try:
        data = text_to_watermark_image_fixed(text)
        if data and len(data) > 50 and data.startswith(b'\x89PNG\r\n\x1a\n'):
            success_count += 1
            print(f"  ✅ {text}: {len(data)}字节")
        else:
            print(f"  ⚠️ {text}: 数据异常")
    except Exception as e:
        print(f"  ❌ {text}: {e}")

print(f"\n批量测试结果: {success_count}/{len(batch_tests)} 成功")

# 清理
print("\n清理测试文件")
for f in [test_file, "test_watermark_output.xlsx"]:
    if os.path.exists(f):
        os.remove(f)
        print(f"  删除: {f}")

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
