#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""独立测试水印生成功能"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from io import BytesIO
from PIL import Image
import base64

def test_watermark(text, desc):
    print(f"\n测试: {desc}")
    print(f"文字: {text}")

    try:
        fig, ax = plt.subplots(figsize=(4, 2), dpi=150)
        ax.axis('off')
        ax.text(0.5, 0.5, text, fontsize=36, color="#888888", alpha=0.5,
                ha='center', va='center', rotation=45, transform=ax.transAxes)

        buffer = BytesIO()
        fig.savefig(buffer, format='PNG', bbox_inches='tight', pad_inches=0.3, transparent=True)
        plt.close(fig)

        data = buffer.getvalue()
        print(f"  生成大小: {len(data)}字节")
        print(f"  PNG文件头: {data[:8].hex()}")

        # 验证数据
        if len(data) > 100 and data.startswith(b'\x89PNG\r\n\x1a\n'):
            img = Image.open(BytesIO(data))
            print(f"  ✅ 成功 - 尺寸: {img.size}, 模式: {img.mode}")
            return True
        else:
            print(f"  ❌ 数据格式无效")
            return False

    except Exception as e:
        print(f"  ❌ 失败: {e}")
        return False

# 执行测试
print("=" * 50)
print("水印生成功能测试")
print("=" * 50)

results = []
results.append(test_watermark("TEST", "纯英文"))
results.append(test_watermark("测试", "纯中文"))
results.append(test_watermark("Excel水印", "混合文字"))

print("\n" + "=" * 50)
if all(results):
    print("✅ 所有测试通过")
else:
    print(f"❌ 失败 {len([r for r in results if not r])}/{len(results)}")
print("=" * 50)
