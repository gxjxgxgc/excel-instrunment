import sys
import openpyxl
from PIL import Image
from io import BytesIO
from openpyxl.drawing.image import Image as OpenpyxlImage
import os

# 测试水印数据生成
def text_to_watermark_image(text="测试", font_size=36, color="#888888", opacity=0.5, rotation=45):
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()

    temp_img = Image.new('RGBA', (1, 1), (255, 255, 255, 0))
    temp_draw = ImageDraw.Draw(temp_img)
    bbox = temp_draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    padding = 20
    img_width = text_width + padding * 2
    img_height = text_height + padding * 2
    image = Image.new('RGBA', (img_width, img_height), (255, 255, 255, 0))
    draw = ImageDraw.Draw(image)

    r = int(color[1:3], 16)
    g = int(color[3:5], 16)
    b = int(color[5:7], 16)
    a = int(255 * opacity)
    text_color = (r, g, b, a)

    draw.text((padding, padding), text, font=font, fill=text_color)

    if rotation != 0:
        image = image.rotate(rotation, expand=True)

    img_byte_arr = BytesIO()
    image.save(img_byte_arr, format='PNG', optimize=True)
    return img_byte_arr.getvalue()

def insert_watermark_to_excel(workbook, watermark_img_data, position='diagonal', opacity=0.5, scale=1.0):
    """将水印图片插入到Excel所有工作表中"""
    pil_img = Image.open(BytesIO(watermark_img_data))

    # 应用透明度
    if opacity < 1.0 and pil_img.mode == 'RGBA':
        alpha = pil_img.split()[3]
        alpha = alpha.point(lambda p: int(p * opacity))
        pil_img.putalpha(alpha)

    # 应用缩放
    if scale != 1.0:
        new_size = (int(pil_img.width * scale), int(pil_img.height * scale))
        pil_img = pil_img.resize(new_size, Image.LANCZOS)

    # 保存为临时文件
    temp_img_path = "temp_watermark.png"
    pil_img.save(temp_img_path, format='PNG')

    # 插入到所有工作表
    for sheet_name in workbook.sheetnames:
        ws = workbook[sheet_name]

        if position == 'center':
            # 居中单张水印
            img = OpenpyxlImage(temp_img_path)
            img.anchor = 'A1'
            ws.add_image(img)
        elif position == 'repeat':
            # 重复水印（简单版：3x3网格）
            for row in [1, 10, 20]:
                for col in [1, 6, 11]:
                    img = OpenpyxlImage(temp_img_path)
                    img.anchor = f'{chr(65+col-1)}{row}'
                    ws.add_image(img)
        else:  # diagonal
            # 对角线水印
            img = OpenpyxlImage(temp_img_path)
            img.anchor = 'A1'
            ws.add_image(img)

    return workbook

# 测试完整流程
print("开始测试完整水印功能...")

# 1. 生成水印
print("1. 生成水印图片...")
watermark_data = text_to_watermark_image("测试水印", 36, "#FF0000", 0.3, 45)
print(f"   水印生成成功，大小: {len(watermark_data)} 字节")

# 2. 加载测试Excel
print("2. 加载测试Excel文件...")
wb = openpyxl.load_workbook("test_watermark.xlsx")
print(f"   加载成功，工作表: {wb.sheetnames}")

# 3. 插入水印
print("3. 插入水印到Excel...")
wb = insert_watermark_to_excel(wb, watermark_data, 'diagonal', 0.3, 1.0)

# 4. 保存结果
print("4. 保存处理后的文件...")
output_path = "test_watermark_result.xlsx"
wb.save(output_path)

# 清理临时文件
if os.path.exists("temp_watermark.png"):
    os.remove("temp_watermark.png")

print(f"\n✅ 测试完成！")
print(f"   输出文件: {output_path}")
print(f"   文件大小: {os.path.getsize(output_path)} 字节")
