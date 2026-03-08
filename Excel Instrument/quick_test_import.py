#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""快速导入测试"""
import sys
import os

os.chdir(r"c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument")

try:
    from services.watermark_service import add_background_image_to_excel
    print("✅ 导入成功: add_background_image_to_excel")
    print("✅ OpenpyxlImage导入修复验证完成")
except Exception as e:
    print(f"❌ 导入失败: {e}")
    sys.exit(1)
