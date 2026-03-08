#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Excel Instrument 打包配置脚本
使用 PyInstaller 将项目打包为独立的 Windows 可执行文件
"""

import os
import sys
import subprocess
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.absolute()
DIST_DIR = PROJECT_ROOT / "dist"
BUILD_DIR = PROJECT_ROOT / "build"

def build_exe():
    """执行打包"""
    
    # 定义需要包含的数据文件
    data_files = [
        # HTML 文件
        ("index.html", "."),
        ("tutorial.html", "."),
        # 目录
        ("function_pages", "function_pages"),
        ("functions", "functions"),
        ("src", "src"),
        # 配置文件
        (".env", "."),
        ("config.py", "."),
        # 数据库目录
        ("instance", "instance"),
    ]
    
    # 如果存在静态资源目录，添加到数据文件列表
    if (PROJECT_ROOT / "static").exists():
        data_files.append(("static", "static"))
    
    # 构建 add-data 参数 (不使用引号，由 subprocess.run 自动处理)
    add_data_args = []
    for src, dest in data_files:
        src_path = PROJECT_ROOT / src
        if src_path.exists():
            # 使用标准格式，不手动加引号
            add_data_args.append(f'--add-data={src_path};{dest}')
        else:
            print(f"警告: 路径不存在，跳过: {src_path}")
    
    # 隐藏导入
    hidden_imports = [
        "flask",
        "flask_cors",
        "pandas",
        "openpyxl",
        "openpyxl.drawing.image",
        "openpyxl.utils",
        "docx",
        "PIL",
        "PIL.Image",
        "PIL.ImageDraw",
        "PIL.ImageFont",
        "werkzeug.serving",
        "bcrypt",
        "flask_jwt_extended",
        "flask_sqlalchemy",
        "redis",
        "celery",
        "flask_caching",
        "prometheus_client",
        "prometheus_flask_exporter",
        "sentry_sdk",
        "auth.models",
        "auth.routes",
        "auth.utils",
        "services",
        "services.watermark_service",
        "monitoring",
        "config",
    ]
    
    hidden_import_args = [f'--hidden-import={imp}' for imp in hidden_imports]
    
    # 排除模块（减小exe体积）
    exclude_modules = [
        "tkinter",
        "matplotlib",
        "unittest",
        "test",
        "tests",
        "pydoc",
    ]
    
    exclude_args = [f'--exclude-module={mod}' for mod in exclude_modules]
    
    # 构建 PyInstaller 命令字符串
    cmd_parts = [
        "pyinstaller",
        "--name=Excel_Instrument",
        "--onefile",
        "--noconsole",
        "--clean",
        "--noconfirm",
    ]

    # 添加数据文件参数
    for arg in add_data_args:
        cmd_parts.append(arg)

    # 添加隐藏导入参数
    for arg in hidden_import_args:
        cmd_parts.append(arg)

    # 添加排除模块参数
    for arg in exclude_args:
        cmd_parts.append(arg)

    # 添加入口脚本
    script_path = PROJECT_ROOT / "server_launcher.py"
    cmd_parts.append(str(script_path))

    # 打印构建的参数列表（用于调试）
    print("=" * 80)
    print("开始打包 Excel Instrument")
    print("=" * 80)
    print("参数列表:")
    for i, part in enumerate(cmd_parts):
        print(f"  [{i}] {part}")
    print("=" * 80)

    # 执行打包 (直接使用列表参数，不使用 shell=True)
    try:
        result = subprocess.run(cmd_parts, check=True, capture_output=True, text=True)
        print(result.stdout)
        return_code = 0
    except subprocess.CalledProcessError as e:
        print(f"打包失败，返回码: {e.returncode}")
        print(f"错误输出:\n{e.stderr}")
        return_code = 1
    except FileNotFoundError:
        print("错误: 未找到 pyinstaller 命令")
        print("请确保已安装 pyinstaller: pip install pyinstaller")
        return_code = 1
    
    if return_code == 0:
        print("\n" + "=" * 80)
        print("打包成功！")
        print("=" * 80)
        print(f"可执行文件位置: {DIST_DIR / 'Excel_Instrument.exe'}")
        print("\n使用说明:")
        print("1. 双击 Excel_Instrument.exe 启动程序")
        print("2. 程序会自动启动服务器并在浏览器中打开主页")
        print("3. 首次启动可能需要几秒钟时间")
        print("4. 默认访问地址: http://localhost:8765")
        print("\n注意: 请确保 8765 端口未被占用")
    else:
        print("\n" + "=" * 80)
        print("打包失败！")
        print("=" * 80)
        print("请检查错误信息并重试")
        sys.exit(1)

if __name__ == '__main__':
    build_exe()
