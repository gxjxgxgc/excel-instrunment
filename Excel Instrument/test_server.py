#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化的Excel水印服务测试版本
"""

from flask import Flask, request, send_file, jsonify
import os

app = Flask(__name__)

# 简单的CORS处理
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

@app.route('/')
def home():
    return "Excel水印服务运行中！"

@app.route('/health')
def health_check():
    return jsonify({"status": "healthy", "service": "Excel水印服务"}), 200

@app.route('/info')
def service_info():
    return jsonify({
        "service": "Excel图片水印服务",
        "version": "1.0.0",
        "supported_formats": [".xlsx", ".xls"],
        "message": "测试版本，水印功能开发中"
    }), 200

@app.route('/add-watermark', methods=['POST'])
def add_watermark_to_excel():
    """测试版本的水印接口"""
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file part"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No selected file"}), 400
        
        watermark_text = request.form.get('text', 'TEST WATERMARK')
        
        # 检查文件类型
        if not file.filename.lower().endswith(('.xlsx', '.xls')):
            return jsonify({"error": "只支持Excel文件格式 (.xlsx, .xls)"}), 400
        
        # 暂时返回原文件（测试用）
        return send_file(
            file,
            as_attachment=True,
            download_name=f"watermarked_{file.filename}",
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("=" * 50)
    print("启动Excel水印服务（测试版本）")
    print("=" * 50)
    print("服务地址: http://localhost:8765")
    print("健康检查: http://localhost:8765/health")
    print("API接口: http://localhost:8765/add-watermark")
    print("=" * 50)
    print("这是测试版本，完整水印功能需要完整依赖")
    print("=" * 50)
    
    app.run(host='0.0.0.0', port=8765, debug=False)