#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
最小化的Flask测试服务器
"""

print("正在导入Flask...")
from flask import Flask, jsonify

print("创建Flask应用...")
app = Flask(__name__)

@app.route('/health')
def health():
    return jsonify({"status": "ok"})

@app.route('/')
def index():
    return jsonify({"message": "Excel工具箱服务运行中"})

if __name__ == '__main__':
    print("=" * 60)
    print("启动最小化测试服务器")
    print("=" * 60)
    print("服务地址: http://localhost:8765")
    print("健康检查: http://localhost:8765/health")
    print()
    print("按 Ctrl+C 停止服务器")
    print()

    try:
        app.run(host='0.0.0.0', port=8765, debug=False)
    except KeyboardInterrupt:
        print("\n服务器已停止")
