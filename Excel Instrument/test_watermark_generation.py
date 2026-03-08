import sys
sys.path.insert(0, "D:\JetBrains\pycharm2024\anaconda3\Lib\site-packages")

from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

def text_to_watermark_image(text="测试", font_size=36, color="#888888", opacity=0.5, rotation=45):
    """测试水印生成函数"""
    try:
        # 加载字体
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
            print("使用Arial字体")
        except:
            try:
                font = ImageFont.truetype("simhei.ttf", font_size)
                print("使用SimHei字体")
            except:
                font = ImageFont.load_default()
                print("使用默认字体")

        # 创建临时画布测量文字大小
        temp_img = Image.new('RGBA', (1, 1), (255, 255, 255, 0))
        temp_draw = ImageDraw.Draw(temp_img)
        bbox = temp_draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        print(f"文字尺寸: {text_width} x {text_height}")

        # 创建最终图片（留出边距）
        padding = 20
        img_width = text_width + padding * 2
        img_height = text_height + padding * 2
        image = Image.new('RGBA', (img_width, img_height), (255, 255, 255, 0))
        draw = ImageDraw.Draw(image)

        # 将十六进制颜色转换为RGBA
        r = int(color[1:3], 16)
        g = int(color[3:5], 16)
        b = int(color[5:7], 16)
        a = int(255 * opacity)
        text_color = (r, g, b, a)
        print(f"颜色RGBA: {text_color}")

        # 绘制文字（居中）
        draw.text((padding, padding), text, font=font, fill=text_color)

        # 如果需要旋转
        if rotation != 0:
            image = image.rotate(rotation, expand=True)
            print(f"已旋转 {rotation} 度")

        # 保存为字节数据
        img_byte_arr = BytesIO()
        image.save(img_byte_arr, format='PNG', optimize=True)
        result = img_byte_arr.getvalue()
        print(f"生成成功！图片大小: {len(result)} 字节")
        return result

    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
        raise

if __name__ == "__main__":
    print("测试水印生成...")
    result = text_to_watermark_image("测试水印", 36, "#FF0000", 0.3, 45)

    # 保存到文件
    with open("watermark_test.png", "wb") as f:
        f.write(result)
    print("水印图片已保存到 watermark_test.png")

    # 测试读取
    test_img = Image.open(BytesIO(result))
    print(f"图片尺寸: {test_img.size}, 模式: {test_img.mode}")
