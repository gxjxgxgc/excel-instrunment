#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试server_v2.py的导入过程,定位问题
"""

import sys
import os

# 添加当前目录到路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

print("=" * 60)
print("测试 server_v2.py 导入")
print("=" * 60)
print()

# 逐个导入模块
print("[1] 导入基础模块...")
try:
    from flask import Flask, request, send_file, jsonify
    print("    OK: flask")
except Exception as e:
    print(f"    FAIL: flask - {e}")
    sys.exit(1)

try:
    from flask_cors import CORS
    print("    OK: flask_cors")
except Exception as e:
    print(f"    FAIL: flask_cors - {e}")
    sys.exit(1)

print("[2] 导入配置模块...")
try:
    from config import Config
    print("    OK: config")
except Exception as e:
    print(f"    FAIL: config - {e}")
    sys.exit(1)

print("[3] 导入auth模块...")
try:
    from auth.models import db, bcrypt
    print("    OK: auth.models")
except Exception as e:
    print(f"    FAIL: auth.models - {e}")
    sys.exit(1)

try:
    from auth.utils import jwt
    print("    OK: auth.utils")
except Exception as e:
    print(f"    FAIL: auth.utils - {e}")
    sys.exit(1)

try:
    from auth.routes import auth_bp
    print("    OK: auth.routes")
except Exception as e:
    print(f"    FAIL: auth.routes - {e}")
    sys.exit(1)

print("[4] 导入monitoring模块...")
try:
    from monitoring import setup_metrics, setup_sentry
    print("    OK: monitoring")
except Exception as e:
    print(f"    FAIL: monitoring - {e}")
    sys.exit(1)

print("[5] 导入数据处理模块...")
try:
    import pandas as pd
    print("    OK: pandas")
except Exception as e:
    print(f"    FAIL: pandas - {e}")
    sys.exit(1)

try:
    import openpyxl
    print("    OK: openpyxl")
except Exception as e:
    print(f"    FAIL: openpyxl - {e}")
    sys.exit(1)

try:
    from docx import Document
    print("    OK: docx")
except Exception as e:
    print(f"    FAIL: docx - {e}")
    sys.exit(1)

try:
    from PIL import Image as PILImage
    print("    OK: PIL")
except Exception as e:
    print(f"    FAIL: PIL - {e}")
    sys.exit(1)

print("[6] 导入services模块...")
try:
    from services import get_processor, get_business_service, ProcessingStatus
    print("    OK: services")
except Exception as e:
    print(f"    FAIL: services - {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()
print("=" * 60)
print("所有模块导入成功!")
print()
print("[7] 尝试导入server_v2...")
try:
    import server_v2
    print("    OK: server_v2")
except Exception as e:
    print(f"    FAIL: server_v2 - {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()
print("=" * 60)
print("所有测试通过!")
print("=" * 60)
