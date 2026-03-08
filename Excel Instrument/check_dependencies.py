#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试所有依赖是否正确安装"""

print("正在检查Python环境...")

try:
    import flask
    print(f"✓ Flask: {flask.__version__}")
except ImportError as e:
    print(f"✗ Flask: {e}")

try:
    import flask_cors
    print(f"✓ flask-cors: 已安装")
except ImportError as e:
    print(f"✗ flask-cors: {e}")

try:
    import pandas
    print(f"✓ Pandas: {pandas.__version__}")
except ImportError as e:
    print(f"✗ Pandas: {e}")

try:
    import openpyxl
    print(f"✓ openpyxl: {openpyxl.__version__}")
except ImportError as e:
    print(f"✗ openpyxl: {e}")

try:
    import PIL
    print(f"✓ Pillow: {PIL.__version__}")
except ImportError as e:
    print(f"✗ Pillow: {e}")

try:
    import docx
    print(f"✓ python-docx: 已安装")
except ImportError as e:
    print(f"✗ python-docx: {e}")

try:
    import matplotlib
    print(f"✓ matplotlib: {matplotlib.__version__}")
except ImportError as e:
    print(f"✗ matplotlib: {e}")

# 检查本地模块
print("\n正在检查本地模块...")
try:
    from config import Config
    print("✓ config: 已导入")
except ImportError as e:
    print(f"✗ config: {e}")

try:
    from auth.models import db, bcrypt
    print("✓ auth.models: 已导入")
except ImportError as e:
    print(f"✗ auth.models: {e}")

try:
    from auth.utils import jwt
    print("✓ auth.utils: 已导入")
except ImportError as e:
    print(f"✗ auth.utils: {e}")

try:
    from auth.routes import auth_bp
    print("✓ auth.routes: 已导入")
except ImportError as e:
    print(f"✗ auth.routes: {e}")

try:
    from monitoring import setup_metrics, setup_sentry
    print("✓ monitoring: 已导入")
except ImportError as e:
    print(f"✗ monitoring: {e}")

try:
    from services import get_processor, get_business_service, ProcessingStatus
    print("✓ services: 已导入")
except ImportError as e:
    print(f"✗ services: {e}")

print("\n所有依赖检查完成!")
