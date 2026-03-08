#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
诊断服务器启动问题并尝试自动修复
"""

import sys
import os
import subprocess

def check_python():
    """检查Python环境"""
    print("=" * 60)
    print("检查Python环境")
    print("=" * 60)
    print(f"Python版本: {sys.version}")
    print(f"Python路径: {sys.executable}")
    print()

def check_modules():
    """检查必要的模块"""
    print("=" * 60)
    print("检查模块依赖")
    print("=" * 60)

    modules = [
        'flask', 'flask_cors', 'pandas', 'openpyxl',
        'PIL', 'docx', 'matplotlib', 'dotenv'
    ]

    for module in modules:
        try:
            if module == 'dotenv':
                import dotenv
                print(f"[OK] python-dotenv: 已安装")
            elif module == 'PIL':
                import PIL
                print(f"[OK] Pillow: {PIL.__version__}")
            else:
                mod = __import__(module)
                version = getattr(mod, '__version__', '已安装')
                print(f"[OK] {module}: {version}")
        except ImportError as e:
            print(f"[FAIL] {module}: 未安装 ({e})")
    print()

def check_local_modules():
    """检查本地模块"""
    print("=" * 60)
    print("检查本地模块")
    print("=" * 60)

    current_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, current_dir)

    local_modules = [
        'config', 'auth.models', 'auth.utils', 'auth.routes',
        'monitoring', 'services'
    ]

    for module in local_modules:
        try:
            __import__(module)
            print(f"[OK] {module}: 已导入")
        except ImportError as e:
            print(f"[FAIL] {module}: 导入失败 ({e})")
    print()

def check_port():
    """检查端口8765是否被占用"""
    print("=" * 60)
    print("检查端口8765")
    print("=" * 60)

    try:
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('localhost', 8765))
        sock.close()

        if result == 0:
            print("[FAIL] 端口8765已被占用")
        else:
            print("[OK] 端口8765可用")
    except Exception as e:
        print(f"[WARN] 无法检查端口: {e}")
    print()

def try_start_server():
    """尝试启动服务器"""
    print("=" * 60)
    print("尝试启动服务器")
    print("=" * 60)

    try:
        print("正在导入server_v2...")
        import server_v2
        print("[OK] server_v2导入成功")
        print()

        print("正在启动服务器...")
        print("服务器将在以下地址运行:")
        print("  - http://localhost:8765")
        print("  - http://0.0.0.0:8765")
        print()
        print("按 Ctrl+C 停止服务器")
        print()

        # 启动服务器(这会阻塞)
        server_v2.app.run(host='0.0.0.0', port=8765, debug=False)

    except ImportError as e:
        print(f"[FAIL] 无法导入server_v2: {e}")
        print()
        print("建议:")
        print("1. 检查所有模块是否已安装")
        print("2. 尝试运行: python -m pip install -r requirements.txt")
    except Exception as e:
        print(f"[FAIL] 启动失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    print("\n")
    print("#" * 60)
    print("# Excel工具箱 - 服务器诊断和启动工具")
    print("#" * 60)
    print()

    # 检查Python环境
    check_python()

    # 检查模块依赖
    check_modules()

    # 检查本地模块
    check_local_modules()

    # 检查端口
    check_port()

    # 询问是否启动服务器
    print("=" * 60)
    print("是否现在启动服务器? (y/n)")
    choice = input("> ").strip().lower()

    if choice == 'y':
        try_start_server()
    else:
        print("\n取消启动")
