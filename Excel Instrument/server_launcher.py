#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Excel Instrument 启动器
自动启动服务器并打开浏览器
"""

import sys
import time
import webbrowser
import threading
from pathlib import Path

# 添加项目根目录到Python路径
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

def open_browser_delayed(url: str, delay: int = 3):
    """
    延迟打开浏览器
    
    Args:
        url: 要打开的URL
        delay: 延迟时间（秒）
    """
    time.sleep(delay)
    try:
        webbrowser.open(url)
        print(f"已自动打开浏览器: {url}")
    except Exception as e:
        print(f"打开浏览器失败: {e}")

def main():
    """主函数"""
    # 导入服务器模块
    try:
        from server_v2 import app
    except ImportError as e:
        print(f"导入服务器模块失败: {e}")
        sys.exit(1)
    
    # 启动服务器
    host = '0.0.0.0'
    port = 8765
    debug = False
    
    # 在新线程中打开浏览器
    browser_thread = threading.Thread(
        target=open_browser_delayed,
        args=(f"http://localhost:{port}",),
        daemon=True
    )
    browser_thread.start()
    
    # 启动Flask服务器
    print(f"正在启动服务器...")
    print(f"访问地址: http://localhost:{port}")
    print(f"按 Ctrl+C 停止服务器")
    
    try:
        # 使用run_simple来启动Flask应用，避免在打包时出现参数问题
        from werkzeug.serving import run_simple
        run_simple(host, port, app, use_reloader=debug, use_debugger=debug)
    except KeyboardInterrupt:
        print("\n服务器已停止")
    except Exception as e:
        print(f"服务器启动失败: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
