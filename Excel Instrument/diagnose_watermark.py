#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""水印生成环境诊断脚本"""

import sys
import base64
from io import BytesIO

print("=" * 60)
print("Excel水印生成环境诊断")
print("=" * 60)

# 1. Matplotlib检查
print("\n[1] Matplotlib检查")
try:
    import matplotlib
    print(f"✅ Matplotlib已安装 - 版本: {matplotlib.__version__}")
except ImportError:
    print("❌ Matplotlib未安装")
    sys.exit(1)

# 2. Pillow检查
print("\n[2] Pillow检查")
try:
    from PIL import Image
    print(f"✅ Pillow已安装 - 版本: {Image.__version__}")
except ImportError:
    print("❌ Pillow未安装")
    sys.exit(1)

# 3. 后备数据验证
print("\n[3] 预渲染水印数据验证")
base64_png = 'iVBORw0KGgoAAAANSUhEUgAAAFAAAAAUCAYAAAAa2LrXAAAACXBIWXMAAAsTAAALEwEAmpwYAAAAB3RJTUUH6AIHCA8a6vW4LgAAABl0RVh0Q29tbWVudABDrcmF0ZWQgd2l0aCBHSU1QVeBDhcAAACbSURBVHja7djBDcAgDETRl4bY/wr8pKZ0mQzJYg3gxq6uW+1Z7D3fKv4Zx3Ef7cZzRgAAAABJRU5ErkJggg=='
try:
    data = base64.b64decode(base64_png)
    print(f"   解码大小: {len(data)}字节")
    img = Image.open(BytesIO(data))
    print(f"✅ 后备PNG有效 - 尺寸: {img.size}, 模式: {img.mode}")
except Exception as e:
    print(f"❌ 后备数据损坏: {e}")

# 4. 测试Matplotlib生成
print("\n[4] Matplotlib生成测试")
try:
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(4, 2), dpi=150)
    ax.axis('off')
    ax.text(0.5, 0.5, "TEST", fontsize=36, color="#888888", alpha=0.5,
            ha='center', va='center', rotation=45, transform=ax.transAxes)

    buffer = BytesIO()
    fig.savefig(buffer, format='PNG', bbox_inches='tight', pad_inches=0.3, transparent=True)
    plt.close(fig)

    data = buffer.getvalue()
    print(f"   生成大小: {len(data)}字节")
    print(f"   PNG文件头: {data[:8].hex()}")

    if len(data) > 100 and data.startswith(b'\x89PNG\r\n\x1a\n'):
        print("✅ Matplotlib生成成功")
    else:
        print("❌ Matplotlib生成的数据无效")
except Exception as e:
    print(f"❌ Matplotlib生成失败: {e}")

# 5. 测试中文生成
print("\n[5] 中文水印生成测试")
try:
    fig, ax = plt.subplots(figsize=(4, 2), dpi=150)
    ax.axis('off')
    ax.text(0.5, 0.5, "测试", fontsize=36, color="#888888", alpha=0.5,
            ha='center', va='center', rotation=45, transform=ax.transAxes)

    buffer = BytesIO()
    fig.savefig(buffer, format='PNG', bbox_inches='tight', pad_inches=0.3, transparent=True)
    plt.close(fig)

    data = buffer.getvalue()
    img = Image.open(BytesIO(data))
    print(f"✅ 中文水印生成成功 - 尺寸: {img.size}")
except Exception as e:
    print(f"❌ 中文水印生成失败: {e}")

print("\n" + "=" * 60)
print("诊断完成")
print("=" * 60)
