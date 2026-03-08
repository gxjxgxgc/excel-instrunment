#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Excel Instrument 项目打包脚本
将项目打包为可分发的压缩包
"""

import os
import shutil
import zipfile
from datetime import datetime

# 配置
PROJECT_NAME = "Excel_Instrument"
VERSION = "1.0.0"
OUTPUT_DIR = "dist"

# 需要包含的文件和目录
INCLUDE_FILES = [
    "server.py",
    "requirements.txt",
    "index.html",
    "README.md",
    "QUICK_START.md",
    "一键启动服务.bat",
    "启动服务.ps1",
    "启动服务器.bat",
    "清理进程.bat",
    "立即开始.txt",
    "启动方式快速参考.txt"
]

INCLUDE_DIRS = [
    "function_pages",
    "functions",
    "src"
]

# 需要排除的文件/目录
EXCLUDE_PATTERNS = [
    "__pycache__",
    "*.pyc",
    ".git",
    ".gitignore",
    "*.log",
    "*.zip",
    "dist",
    ".codebuddy",
    ".idea",
    ".vscode",
    "*.md.bak",
    "批处理脚本错误解决.md",
    "连接问题解决方案.md",
    "弹窗模式更新进度.md",
    "更新说明_连接问题修复.md",
    "解决方案说明.md",
    "解决连接错误.md",
    "模板生成功能测试指南.md",
    "模板生成功能完整使用指南.md",
    "批量修改文件内容_模板文件.xlsx",
    "诊断连接问题.bat",
    "BACKGROUND_IMAGE_GUIDE.md",
    "PANDAS_WORD_CONVERT_GUIDE.md",
    "QUICK_TEST_GUIDE.md",
    "URL_TO_IMAGE_IMPLEMENTATION.md",
    "WATERMARK_FIX_SUMMARY.md",
    "WORD_LIBRARY_WARNING_FIX.md",
    "WORD_STYLE_IMPROVEMENTS.md",
    "完成状态报告.md",
    "下一步按钮弹窗模式-最终总结.md",
    "水印优化说明.md",
    "batch_update_buttons.js",
    "batch_update_buttons.py",
    "batch_update_js_logic.py",
    "batch_update_modal.py",
    "start_server.bat",
    "start_services.py",
    "test_server.py",
    "test_watermark_service.html",
    "test_watermark_service.py",
    "test_watermark.html",
    "tutorial.html",
    "update_all_next_step.bat",
    "update_all_pages.js"
]

def should_exclude(file_path):
    """检查文件是否应该被排除"""
    for pattern in EXCLUDE_PATTERNS:
        if pattern in file_path:
            return True
    return False

def create_package():
    """创建打包文件"""
    base_dir = os.getcwd()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    package_name = f"{PROJECT_NAME}_v{VERSION}_{timestamp}.zip"
    package_path = os.path.join(base_dir, OUTPUT_DIR, package_name)

    print(f"开始打包项目: {PROJECT_NAME} v{VERSION}")
    print(f"输出目录: {OUTPUT_DIR}")
    print(f"包名称: {package_name}")
    print("-" * 60)

    # 创建输出目录
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 创建ZIP文件
    with zipfile.ZipFile(package_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # 添加根目录文件
        for file in INCLUDE_FILES:
            file_path = os.path.join(base_dir, file)
            if os.path.exists(file_path):
                arcname = os.path.join(PROJECT_NAME, file)
                zipf.write(file_path, arcname)
                print(f"[OK] 添加文件: {file}")
            else:
                print(f"[SKIP] 跳过文件 (不存在): {file}")

        # 添加目录
        for dir_name in INCLUDE_DIRS:
            dir_path = os.path.join(base_dir, dir_name)
            if os.path.exists(dir_path):
                for root, dirs, files in os.walk(dir_path):
                    # 过滤排除的目录
                    dirs[:] = [d for d in dirs if not should_exclude(d)]
                    
                    for file in files:
                        if should_exclude(file):
                            continue
                        
                        file_path = os.path.join(root, file)
                        arcname = os.path.join(PROJECT_NAME, os.path.relpath(file_path, base_dir))
                        zipf.write(file_path, arcname)
                        print(f"[OK] 添加: {os.path.relpath(file_path, base_dir)}")
            else:
                print(f"[SKIP] 跳过目录 (不存在): {dir_name}")

    print("-" * 60)
    print(f"[OK] 打包完成!")
    print(f"包文件: {package_path}")
    print(f"包大小: {os.path.getsize(package_path) / (1024*1024):.2f} MB")
    
    return package_path

def create_installer():
    """创建安装说明文件"""
    install_content = f"""# Excel Instrument v{VERSION} 安装指南

## 系统要求

- Windows 7/8/10/11
- Python 3.7 或更高版本
- 现代浏览器 (Chrome, Firefox, Edge, Safari)

## 快速安装

### 方法1: 一键安装 (推荐)

1. 解压压缩包到任意目录
2. 双击运行 `一键启动服务.bat`
3. 等待服务启动完成
4. 在浏览器中打开 `http://localhost:8000`

### 方法2: 手动安装

1. 解压压缩包
2. 打开命令提示符，进入项目目录
3. 安装依赖: `pip install -r requirements.txt`
4. 启动服务: `python server.py`
5. 在新终端运行: `python -m http.server 8000`
6. 打开浏览器访问: `http://localhost:8000`

## 功能说明

本工具提供以下Excel处理功能:
- 添加水印
- URL转图片
- Excel转Word
- 内容提取
- 批量修改
- 更多功能请查看首页

## 技术支持

如有问题，请查看 README.md 文件。

版本: {VERSION}
发布日期: {datetime.now().strftime("%Y-%m-%d")}
"""

    output_path = os.path.join(OUTPUT_DIR, "安装说明.txt")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(install_content)
    
    print(f"[OK] 创建安装说明: {output_path}")
    return output_path

if __name__ == "__main__":
    try:
        package_path = create_package()
        install_path = create_installer()
        print("\n打包成功! 可以分发以下文件:")
        print(f"  1. {os.path.basename(package_path)}")
        print(f"  2. {os.path.basename(install_path)}")
    except Exception as e:
        print(f"打包失败: {str(e)}")
        import traceback
        traceback.print_exc()
