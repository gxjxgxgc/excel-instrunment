#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试水印服务的脚本
用于验证后端服务是否正常工作
"""

import requests
import os
import json

# 服务配置
SERVER_URL = "http://localhost:8765"
HEALTH_URL = f"{SERVER_URL}/health"
INFO_URL = f"{SERVER_URL}/info"
WATERMARK_URL = f"{SERVER_URL}/add-watermark"

def print_section(title):
    """打印分隔线"""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def test_health():
    """测试健康检查接口"""
    print_section("1. 测试健康检查接口")
    try:
        response = requests.get(HEALTH_URL, timeout=5)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

def test_info():
    """测试服务信息接口"""
    print_section("2. 测试服务信息接口")
    try:
        response = requests.get(INFO_URL, timeout=5)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

def test_cors():
    """测试CORS预检请求"""
    print_section("3. 测试CORS预检请求")
    try:
        headers = {
            "Origin": "http://localhost:8000",
            "Access-Control-Request-Method": "POST"
        }
        response = requests.options(WATERMARK_URL, headers=headers, timeout=5)
        print(f"状态码: {response.status_code}")
        print("响应头:")
        for key, value in response.headers.items():
            if 'access-control' in key.lower():
                print(f"  {key}: {value}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

def test_watermark_upload(file_path, watermark_text="测试水印"):
    """测试水印上传功能"""
    print_section("4. 测试水印上传功能")
    
    if not os.path.exists(file_path):
        print(f"❌ 测试文件不存在: {file_path}")
        print("请提供一个包含图片的Excel文件进行测试")
        return False
    
    try:
        print(f"上传文件: {file_path}")
        print(f"文件大小: {os.path.getsize(file_path)} bytes")
        print(f"水印文字: {watermark_text}")
        
        with open(file_path, 'rb') as f:
            files = {'file': f}
            data = {
                'text': watermark_text,
                'position': 'diagonal',
                'opacity': '0.3'
            }
            
            print("正在上传...")
            response = requests.post(WATERMARK_URL, files=files, data=data, timeout=30)
            
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                # 保存结果
                output_file = f"test_output_watermarked.xlsx"
                with open(output_file, 'wb') as out:
                    out.write(response.content)
                print(f"✅ 处理成功！")
                print(f"结果已保存到: {output_file}")
                print(f"输出文件大小: {len(response.content)} bytes")
                return True
            else:
                print(f"❌ 处理失败")
                try:
                    error_data = response.json()
                    print(f"错误信息: {json.dumps(error_data, ensure_ascii=False, indent=2)}")
                except:
                    print(f"错误响应: {response.text}")
                return False
                
    except requests.exceptions.Timeout:
        print(f"❌ 请求超时")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("\n" + "="*60)
    print("  Excel水印服务测试工具")
    print("="*60)
    
    # 测试结果统计
    results = {
        "健康检查": test_health(),
        "服务信息": test_info(),
        "CORS预检": test_cors(),
    }
    
    # 查找测试文件
    test_file = None
    possible_files = [
        "test.xlsx",
        "demo.xlsx",
        "sample.xlsx",
        "../test_watermark.html",  # 如果存在HTML文件
    ]
    
    for f in possible_files:
        if os.path.exists(f):
            test_file = f
            break
    
    if test_file:
        results["水印上传"] = test_watermark_upload(test_file)
    else:
        print_section("4. 测试水印上传功能")
        print("⚠️  跳过水印上传测试（未找到测试Excel文件）")
        print("提示: 可以手动指定文件路径进行测试")
        results["水印上传"] = None
    
    # 打印测试总结
    print_section("测试总结")
    passed = sum(1 for v in results.values() if v is True)
    failed = sum(1 for v in results.values() if v is False)
    skipped = sum(1 for v in results.values() if v is None)
    
    for test_name, result in results.items():
        status = "✅ 通过" if result is True else ("❌ 失败" if result is False else "⚠️  跳过")
        print(f"{test_name}: {status}")
    
    print(f"\n总计: 通过 {passed}, 失败 {failed}, 跳过 {skipped}")
    
    if failed == 0:
        print("\n🎉 所有测试通过！服务运行正常。")
        return 0
    else:
        print(f"\n⚠️  有 {failed} 个测试失败，请检查服务配置。")
        return 1

if __name__ == '__main__':
    import sys
    sys.exit(main())
