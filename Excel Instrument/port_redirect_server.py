#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
端口重定向服务
监听5000端口，将所有请求重定向到8765端口
用于向后兼容旧版本客户端
"""

from flask import Flask, request, redirect, Response
import requests
from urllib.parse import urlparse, urlunparse

# 配置
OLD_PORT = 5000  # 旧端口（监听端口）
NEW_PORT = 8765  # 新端口（重定向目标）

app = Flask(__name__)


def get_target_url(original_request):
    """构建目标URL"""
    # 获取原始请求的所有信息
    scheme = 'http'  # 重定向服务使用HTTP
    netloc = f'localhost:{NEW_PORT}'
    path = original_request.path
    params = original_request.query_string.decode('utf-8')

    # 构建新的URL
    return f'{scheme}://{netloc}{path}?{params}' if params else f'{scheme}://{netloc}{path}'


@app.route('/', methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])
@app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])
def redirect_request(path=''):
    """处理所有请求并重定向到新端口"""

    # 构建目标URL
    original_path = f'/{path}' if path else '/'
    target_url = f'http://localhost:{NEW_PORT}{original_path}'

    # 获取查询参数
    if request.query_string:
        target_url += f'?{request.query_string.decode("utf-8")}'

    # 记录请求
    print(f"[重定向] {request.method} {request.path} -> {target_url}")

    try:
        # 根据请求方法转发请求
        if request.method == 'GET':
            response = requests.get(target_url, params=request.args, timeout=30)
        elif request.method == 'POST':
            response = requests.post(target_url, data=request.form, files=request.files, json=request.get_json(silent=True), timeout=60)
        elif request.method == 'PUT':
            response = requests.put(target_url, data=request.form, files=request.files, json=request.get_json(silent=True), timeout=60)
        elif request.method == 'DELETE':
            response = requests.delete(target_url, params=request.args, timeout=30)
        elif request.method == 'OPTIONS':
            response = requests.options(target_url, timeout=10)
        else:
            response = requests.request(request.method, target_url, timeout=30)

        # 构建响应
        excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
        headers = [(name, value) for (name, value) in response.headers.items()
                   if name.lower() not in excluded_headers]

        # 返回响应
        return Response(
            response.content,
            status=response.status_code,
            headers=headers
        )

    except requests.exceptions.Timeout:
        print(f"[错误] 请求超时: {target_url}")
        return Response(
            json.dumps({'error': '请求超时', 'message': f'服务在8765端口响应超时'}),
            status=504,
            mimetype='application/json'
        )
    except requests.exceptions.ConnectionError:
        print(f"[错误] 连接失败: {target_url}")
        return Response(
            json.dumps({'error': '连接失败', 'message': '服务在8765端口未运行'}),
            status=503,
            mimetype='application/json'
        )
    except Exception as e:
        print(f"[错误] 重定向异常: {str(e)}")
        return Response(
            json.dumps({'error': '重定向失败', 'message': str(e)}),
            status=500,
            mimetype='application/json'
        )


@app.route('/health', methods=['GET'])
def health_check():
    """健康检查端点"""
    try:
        target_url = f'http://localhost:{NEW_PORT}/health'
        response = requests.get(target_url, timeout=5)
        return Response(
            response.content,
            status=response.status_code,
            mimetype='application/json'
        )
    except Exception as e:
        return Response(
            f'{{"status": "unhealthy", "error": "{str(e)}"}}',
            status=503,
            mimetype='application/json'
        )


@app.route('/info', methods=['GET'])
def info():
    """重定向服务信息"""
    return {
        "service": "端口重定向服务",
        "old_port": OLD_PORT,
        "new_port": NEW_PORT,
        "status": "running",
        "message": f"所有请求从端口{OLD_PORT}重定向到端口{NEW_PORT}"
    }


if __name__ == '__main__':
    print("=" * 60)
    print("     端口重定向服务")
    print("=" * 60)
    print(f"监听端口: {OLD_PORT}")
    print(f"重定向目标: {NEW_PORT}")
    print(f"服务信息: http://localhost:{OLD_PORT}/info")
    print(f"健康检查: http://localhost:{OLD_PORT}/health")
    print("=" * 60)
    print("提示: 此服务用于向后兼容旧版本客户端")
    print("      所有请求将自动转发到8765端口")
    print("=" * 60)
    print()

    app.run(host='0.0.0.0', port=OLD_PORT, debug=False)
