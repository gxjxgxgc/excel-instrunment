#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Excel Instrument EXE 功能测试脚本
验证打包后的可执行文件是否正常工作
"""

import os
import sys
import time
import subprocess
import requests
from pathlib import Path

def check_port_available(port: int) -> bool:
    """检查端口是否可用"""
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) != 0

def wait_for_server(url: str, max_wait: int = 30) -> bool:
    """等待服务器启动"""
    for i in range(max_wait):
        try:
            response = requests.get(url, timeout=2)
            if response.status_code == 200:
                return True
        except:
            pass
        time.sleep(1)
    return False

def test_exe():
    """测试EXE功能"""
    
    print("=" * 80)
    print("Excel Instrument EXE 功能测试")
    print("=" * 80)
    
    exe_path = Path(__file__).parent / "dist" / "Excel_Instrument.exe"
    
    # 检查exe文件是否存在
    if not exe_path.exists():
        print(f"\n[失败] 未找到可执行文件: {exe_path}")
        print("请先运行 打包为exe.bat 进行打包")
        return False
    
    print(f"\n[1/5] 找到可执行文件: {exe_path}")
    
    # 检查端口
    port = 8765
    if not check_port_available(port):
        print(f"\n[警告] 端口 {port} 已被占用")
        print("请先关闭占用该端口的程序，或修改端口配置")
        return False
    
    print(f"[2/5] 端口 {port} 可用")
    
    # 启动EXE
    print(f"\n[3/5] 启动可执行文件...")
    process = subprocess.Popen(
        [str(exe_path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW
    )
    
    # 等待服务器启动
    print(f"[4/5] 等待服务器启动 (最多30秒)...")
    server_url = f"http://localhost:{port}"
    
    if wait_for_server(server_url):
        print(f"✓ 服务器启动成功")
        print(f"✓ 访问地址: {server_url}")
        
        # 测试基本连接
        try:
            response = requests.get(server_url, timeout=5)
            if response.status_code == 200:
                print(f"✓ 服务器响应正常 (状态码: {response.status_code})")
            else:
                print(f"⚠ 服务器响应异常 (状态码: {response.status_code})")
        except Exception as e:
            print(f"⚠ 连接测试失败: {e}")
        
        # 测试关键端点
        test_endpoints = [
            ("/api/health", "健康检查"),
        ]
        
        print(f"\n[5/5] 测试API端点...")
        for endpoint, name in test_endpoints:
            try:
                url = f"{server_url}{endpoint}"
                response = requests.get(url, timeout=5)
                status = "✓" if response.status_code < 500 else "⚠"
                print(f"  {status} {name}: {url} (状态码: {response.status_code})")
            except Exception as e:
                print(f"  ✗ {name}: {endpoint} (错误: {e})")
        
        print("\n" + "=" * 80)
        print("测试完成！")
        print("=" * 80)
        print("\n测试结果:")
        print("  - EXE文件: ✓")
        print("  - 端口检查: ✓")
        print("  - 服务启动: ✓")
        print("  - 基本连接: ✓")
        print(f"\n服务器正在运行中，访问地址: {server_url}")
        print("\n按 Ctrl+C 停止测试并关闭服务器")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n正在停止服务器...")
            process.terminate()
            process.wait(timeout=5)
            print("服务器已停止")
        
        return True
        
    else:
        print(f"✗ 服务器启动失败")
        print(f"  请检查日志文件或手动启动程序")
        process.terminate()
        process.wait()
        return False

if __name__ == '__main__':
    try:
        success = test_exe()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n测试已取消")
        sys.exit(1)
    except Exception as e:
        print(f"\n测试过程中发生错误: {e}")
        sys.exit(1)
