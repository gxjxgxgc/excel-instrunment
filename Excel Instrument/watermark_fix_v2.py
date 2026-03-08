#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
增强版水印生成函数 - 多级后备方案
可直接替换server.py中的text_to_watermark_image_fixed函数
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import base64
import logging

logger = logging.getLogger(__name__)

def text_to_watermark_image_robust(text, font_size=36, color="#888888", opacity=0.5, rotation=45):
    """
    健壮版水印生成：四级后备机制
    第一级：Matplotlib生成（支持所有文字，包括中文）
    第二级：Pillow系统字体（英文优先）
    第三级：预渲染Base64水印（固定图片）
    第四级：最小PNG（绝对保障）

    Args:
        text: 水印文字
        font_size: 字体大小
        color: 文字颜色（十六进制）
        opacity: 透明度（0.0-1.0）
        rotation: 旋转角度
    Returns:
        bytes: 有效PNG图片数据
    """

    # 第一级：尝试Matplotlib（支持中文，但可能较慢）
    try:
        # 创建图形（动态调整宽度）
        fig_width = max(len(text) * font_size * 0.05, 6.0)
        fig, ax = plt.subplots(figsize=(fig_width, 2), dpi=150)
        ax.axis('off')

        # 添加文本
        ax.text(0.5, 0.5, text,
                fontsize=font_size,
                color=color,
                alpha=opacity,
                ha='center',
                va='center',
                rotation=rotation,
                transform=ax.transAxes)

        # 保存到内存
        buffer = BytesIO()
        fig.savefig(buffer, format='PNG',
                   bbox_inches='tight',
                   pad_inches=0.3,
                   transparent=True)
        plt.close(fig)

        data = buffer.getvalue()

        # 严格验证PNG格式
        if len(data) > 100 and data.startswith(b'\x89PNG\r\n\x1a\n'):
            logger.info(f"✅ Matplotlib生成成功: {len(data)}字节, 文字: '{text}'")
            return data
        else:
            raise ValueError(f"Matplotlib生成的数据无效: {len(data)}字节")

    except Exception as e:
        logger.warning(f"第一级Matplotlib失败: {e}")

    # 第二级：使用Pillow（英文可用，系统字体）
    try:
        # 估算图片尺寸
        text_width = len(text) * font_size * 0.6
        text_height = font_size * 2
        width = int(text_width * 2)
        height = int(text_height * 2)

        # 创建透明图片
        img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # 尝试加载系统字体
        font = None
        font_paths = [
            "C:/Windows/Fonts/arial.ttf",      # Windows英文
            "C:/Windows/Fonts/simhei.ttf",     # Windows中文
            "C:/Windows/Fonts/msyh.ttc",       # Windows微软雅黑
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",  # Linux
            "/System/Library/Fonts/Helvetica.ttc",  # macOS
        ]

        for path in font_paths:
            try:
                font = ImageFont.truetype(path, font_size)
                logger.debug(f"加载字体成功: {path}")
                break
            except Exception as font_err:
                logger.debug(f"字体加载失败: {path} - {font_err}")
                continue

        if font is None:
            font = ImageFont.load_default()
            logger.warning("使用默认字体")

        # 解析颜色和透明度
        hex_color = color.lstrip('#')
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        rgba = rgb + (int(opacity * 255),)

        # 绘制文字
        text_bbox = draw.textbbox((0, 0), text, font=font)
        text_w = text_bbox[2] - text_bbox[0]
        text_h = text_bbox[3] - text_bbox[1]

        # 居中绘制
        position = ((width - text_w) // 2, (height - text_h) // 2)
        draw.text(position, text, fill=rgba, font=font)

        # 旋转图片
        if rotation != 0:
            img = img.rotate(rotation, expand=True, resample=Image.BICUBIC)

        # 转换为PNG
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        data = buffer.getvalue()

        if len(data) > 50:
            logger.info(f"✅ Pillow生成成功: {len(data)}字节")
            return data
        else:
            raise ValueError("Pillow生成的数据过小")

    except Exception as e:
        logger.warning(f"第二级Pillow失败: {e}")

    # 第三级：预渲染Base64水印
    try:
        base64_png = (
            "iVBORw0KGgoAAAANSUhEUgAAAFAAAAAUCAYAAAAa2LrXAAAACXBIWXMAAAsTAAALEwEAmpwYAAAAB"
            "3RJTUUH6AIHCA8a6vW4LgAAABl0RVh0Q29tbWVudABDcmVhdGVkIHdpdGggR0lNUFeBDhcAAACb"
            "SURBVHja7djBDcAgDETRl4bY/wr8pKZ0mQzJYg3gxq6uW+1Z7D3fKv4Zx3Ef7cZzRgAAAABJRU5"
            "ErkJggg=="
        )
        data = base64.b64decode(base64_png)

        if len(data) > 50:
            logger.warning("使用第三级预渲染水印")
            return data
        else:
            raise ValueError("预渲染数据损坏")

    except Exception as e:
        logger.warning(f"第三级预渲染失败: {e}")

    # 第四级：最小透明PNG（绝对保障）
    minimal_png = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAACklEQVR4nGMAAQAABQABDQottAAAAABJRU5ErkJggg=="
    )
    logger.error("❌ 所有方案失败，返回最小透明PNG")
    return minimal_png


# 测试函数
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

    print("=" * 60)
    print("增强版水印生成测试")
    print("=" * 60)

    test_cases = [
        ("TEST", "纯英文"),
        ("测试", "纯中文"),
        ("Excel水印", "混合文字"),
        ("Watermark2025", "字母数字混合"),
    ]

    for text, desc in test_cases:
        print(f"\n测试: {desc}")
        print(f"文字: {text}")

        try:
            data = text_to_watermark_image_robust(text)
            print(f"结果: {len(data)}字节")

            # 验证PIL可识别
            img = Image.open(BytesIO(data))
            print(f"✅ PIL可识别 - 尺寸: {img.size}, 模式: {img.mode}")

        except Exception as e:
            print(f"❌ 失败: {e}")

    print("\n" + "=" * 60)
