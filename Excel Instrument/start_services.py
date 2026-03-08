#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Excel水印服务启动脚本
一键启动前端HTTP服务器和Python后端服务
"""

import subprocess
import sys
import time
import threading
import os
from pathlib import Path

def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 7):
        print("❌ 错误：需要Python 3.7或更高版本")
        print(f"当前版本：{sys.version}")
        sys.exit(1)
    print(f"✅ Python版本检查通过：{sys.version}")

def check_dependencies():
    """检查依赖是否已安装"""
    required_packages = ['flask', 'flask_cors', 'openpyxl', 'PIL']
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'PIL':
                import PIL
                from PIL import Image
            elif package == 'flask_cors':
                from flask_cors import CORS
            else:
                __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ 缺少以下依赖包：")
        for pkg in missing_packages:
            if pkg == 'PIL':
                print(f"   - {pkg} (Pillow)")
            else:
                print(f"   - {pkg}")
        print("\n请运行以下命令安装依赖：")
        print("pip install -r requirements.txt")
        return False
    
    print("✅ 所有依赖包已安装")
    return True

def start_flask_server():
    """启动Flask后端服务"""
    print("🚀 启动Flask后端服务...")
    try:
        # 使用subprocess启动Flask服务
        process = subprocess.Popen([
            sys.executable, 'server.py'
        ], 
        stdout=subprocess.PIPE, 
        stderr=subprocess.PIPE,
        text=True
        )
        
        # 等待一下让服务启动
        time.sleep(2)
        
        if process.poll() is None:
            print("✅ Flask服务启动成功")
            print("📍 后端地址：http://localhost:8765")
            print("📍 API接口：http://localhost:8765/add-watermark")
            return process
        else:
            stdout, stderr = process.communicate()
            print(f"❌ Flask服务启动失败：")
            print(f"标准输出：{stdout}")
            print(f"错误输出：{stderr}")
            return None
            
    except Exception as e:
        print(f"❌ 启动Flask服务时出错：{e}")
        return None

def start_http_server():
    """启动前端HTTP服务器"""
    print("🚀 启动前端HTTP服务器...")
    try:
        # 使用Python内置的HTTP服务器
        process = subprocess.Popen([
            sys.executable, '-m', 'http.server', '8000'
        ], 
        stdout=subprocess.PIPE, 
        stderr=subprocess.PIPE,
        text=True
        )
        
        # 等待一下让服务启动
        time.sleep(2)
        
        if process.poll() is None:
            print("✅ HTTP服务器启动成功")
            print("📍 前端地址：http://localhost:8000")
            print("📍 水印功能页面：http://localhost:8000/function_pages/watermark/add_watermark_to_images.html")
            return process
        else:
            stdout, stderr = process.communicate()
            print(f"❌ HTTP服务器启动失败：")
            print(f"标准输出：{stdout}")
            print(f"错误输出：{stderr}")
            return None
            
    except Exception as e:
        print(f"❌ 启动HTTP服务器时出错：{e}")
        return None

def open_browser():
    """自动打开浏览器"""
    import webbrowser
    time.sleep(3)
    
    watermark_page = "http://localhost:8000/function_pages/watermark/add_watermark_to_images.html"
    print(f"🌐 正在打开浏览器：{watermark_page}")
    
    try:
        webbrowser.open(watermark_page)
    except Exception as e:
        print(f"⚠️  无法自动打开浏览器：{e}")
        print("请手动打开浏览器访问上述地址")

def monitor_services(flask_process, http_process):
    """监控服务状态"""
    try:
        while True:
            # 检查Flask服务
            if flask_process and flask_process.poll() is not None:
                print("❌ Flask后端服务已停止")
                break
                
            # 检查HTTP服务
            if http_process and http_process.poll() is not None:
                print("❌ HTTP前端服务已停止")
                break
                
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\n🛑 收到停止信号，正在关闭服务...")
        
    finally:
        # 清理进程
        if flask_process:
            flask_process.terminate()
            flask_process.wait()
            print("✅ Flask服务已关闭")
            
        if http_process:
            http_process.terminate()
            http_process.wait()
            print("✅ HTTP服务已关闭")

def main():
    """主函数"""
    print("=" * 60)
    print("🎯 Excel图片水印服务 - 一键启动脚本")
    print("=" * 60)
    
    # 切换到脚本所在目录
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    print(f"📁 工作目录：{script_dir}")
    
    # 检查环境
    print("\n🔍 环境检查...")
    check_python_version()
    
    if not check_dependencies():
        input("按回车键退出...")
        return
    
    # 检查必要文件
    required_files = ['server.py', 'requirements.txt', 'function_pages/watermark/add_watermark_to_images.html']
    missing_files = []
    
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
    
    if missing_files:
        print("❌ 缺少必要文件：")
        for file_path in missing_files:
            print(f"   - {file_path}")
        input("按回车键退出...")
        return
    
    print("✅ 所有必要文件存在")
    
    # 启动服务
    print("\n🚀 启动服务...")
    
    flask_process = start_flask_server()
    if not flask_process:
        input("按回车键退出...")
        return
    
    http_process = start_http_server()
    if not http_process:
        flask_process.terminate()
        input("按回车键退出...")
        return
    
    # 显示启动信息
    print("\n" + "=" * 60)
    print("🎉 服务启动完成！")
    print("=" * 60)
    print("📍 访问地址：")
    print(f"   - 主页面：http://localhost:8000")
    print(f"   - 水印功能：http://localhost:8000/function_pages/watermark/add_watermark_to_images.html")
    print(f"   - 后端API：http://localhost:8765")
    print(f"   - 健康检查：http://localhost:8765/health")
    print("=" * 60)
    print("💡 使用说明：")
    print("   1. 在浏览器中打开水印功能页面")
    print("   2. 上传包含图片的Excel文件")
    print("   3. 设置水印文字和样式")
    print("   4. 点击'开始添加水印'处理文件")
    print("=" * 60)
    print("⚠️  停止服务：按 Ctrl+C")
    print("=" * 60)
    
    # 在后台线程中打开浏览器
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    # 监控服务
    try:
        monitor_services(flask_process, http_process)
    except KeyboardInterrupt:
        print("\n👋 感谢使用Excel水印服务！")

if __name__ == "__main__":
    main()