"""
水印服务模块
提供图片水印添加功能，支持给Excel中的图片添加文字水印
"""
import logging
import tempfile
import os
import zipfile
from io import BytesIO
from PIL import Image as PILImage, ImageDraw, ImageFont

# openpyxl相关导入
import openpyxl
from openpyxl.drawing.image import Image as OpenpyxlImage
from openpyxl.utils import get_column_letter

logger = logging.getLogger(__name__)


def add_watermark_to_image(image_data, watermark_text, position="center", opacity=0.5):
    """
    给图片添加水印

    Args:
        image_data: 图片字节数据
        watermark_text: 水印文字
        position: 水印位置 (center/corner/diagonal)
        opacity: 透明度 (0.0-1.0)

    Returns:
        bytes: 添加水印后的图片数据
    """
    try:
        img = PILImage.open(BytesIO(image_data))

        if img.mode != 'RGBA':
            img = img.convert('RGBA')

        watermark_layer = PILImage.new('RGBA', img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(watermark_layer)

        font_size = max(20, int(min(img.size) * 0.05))

        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            try:
                font = ImageFont.truetype("simhei.ttf", font_size)
            except:
                font = ImageFont.load_default()

        text_bbox = draw.textbbox((0, 0), watermark_text, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]

        watermark_color = (0, 0, 0, int(255 * opacity))

        if position == "center":
            x = (img.width - text_width) // 2
            y = (img.height - text_height) // 2
            draw.text((x, y), watermark_text, font=font, fill=watermark_color)

        elif position == "corner":
            margin = 20
            x = img.width - text_width - margin
            y = margin
            draw.text((x, y), watermark_text, font=font, fill=watermark_color)

        elif position == "diagonal":
            angle = -30
            spacing = max(text_width, text_height) * 2

            temp_img = PILImage.new('RGBA', (text_width + 20, text_height + 20), (0, 0, 0, 0))
            temp_draw = ImageDraw.Draw(temp_img)
            temp_draw.text((10, 10), watermark_text, font=font, fill=watermark_color)

            rotated_watermark = temp_img.rotate(angle, expand=True)
            rw_width, rw_height = rotated_watermark.size

            for y in range(-img.height, img.height + rw_height, spacing):
                for x in range(-img.width, img.width + rw_width, spacing):
                    watermark_layer.paste(rotated_watermark, (x, y), rotated_watermark)

        watermarked = PILImage.alpha_composite(img, watermark_layer)

        if watermarked.mode == 'RGBA':
            watermarked = watermarked.convert('RGB')

        img_byte_arr = BytesIO()
        watermarked.save(img_byte_arr, format='PNG')
        return img_byte_arr.getvalue()

    except Exception as e:
        logger.error(f"添加水印时出错: {str(e)}")
        raise Exception(f"添加水印失败: {str(e)}")


def extract_drawings_from_excel(file_path):
    """
    从Excel文件中提取所有图片

    Args:
        file_path: Excel文件路径

    Returns:
        tuple: (图片字典 {文件名: 字节数据}, 临时目录路径)
    """
    try:
        logger.info(f"开始提取图片，文件路径: {file_path}")

        file_ext = os.path.splitext(file_path)[1].lower()

        if file_ext == '.xls':
            logger.warning("不支持 .xls 格式的图片提取，请转换为 .xlsx 格式")
            try:
                import openpyxl
                temp_xlsx = tempfile.mktemp(suffix='.xlsx')
                import pandas as pd
                pd.read_excel(file_path, engine='xlrd').to_excel(temp_xlsx, index=False)
                logger.info(f"已将 .xls 转换为临时 .xlsx: {temp_xlsx}")
                file_path = temp_xlsx
            except ImportError:
                logger.error("未安装 xlrd，无法处理 .xls 文件")
                return {}, None
            except Exception as e:
                logger.error(f"转换 .xls 文件失败: {str(e)}")
                return {}, None

        temp_dir = tempfile.mkdtemp()
        logger.info(f"创建临时目录: {temp_dir}")

        with zipfile.ZipFile(file_path, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)

        media_dir = os.path.join(temp_dir, 'xl', 'media')
        images = {}

        if os.path.exists(media_dir):
            img_files = os.listdir(media_dir)
            logger.info(f"找到 xl/media 目录，包含 {len(img_files)} 个文件")

            for img_file in img_files:
                if img_file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.emf', '.wmf')):
                    try:
                        img_path = os.path.join(media_dir, img_file)
                        with open(img_path, 'rb') as f:
                            images[img_file] = f.read()
                        logger.info(f"成功提取图片: {img_file}, 大小: {len(images[img_file])} bytes")
                    except Exception as e:
                        logger.error(f"读取图片 {img_file} 失败: {str(e)}")
        else:
            logger.warning(f"xl/media 目录不存在，可能文件中没有图片: {media_dir}")

        logger.info(f"总共提取到 {len(images)} 张图片")
        return images, temp_dir

    except Exception as e:
        logger.error(f"提取Excel图片时出错: {str(e)}", exc_info=True)
        raise Exception(f"提取Excel图片失败: {str(e)}")


def replace_images_in_excel(temp_dir, modified_images):
    """
    将修改后的图片替换回Excel文件

    Args:
        temp_dir: 临时目录路径
        modified_images: 修改后的图片字典 {文件名: 字节数据}

    Returns:
        str: 新Excel文件路径
    """
    try:
        logger.info("开始替换图片并重新打包文件")

        media_dir = os.path.join(temp_dir, 'xl', 'media')
        if not os.path.exists(media_dir):
            raise Exception(f"媒体目录不存在: {media_dir}")

        replaced_count = 0
        for img_name, img_data in modified_images.items():
            img_path = os.path.join(media_dir, img_name)
            try:
                with open(img_path, 'wb') as f:
                    f.write(img_data)
                logger.info(f"成功替换图片: {img_name}, 大小: {len(img_data)} bytes")
                replaced_count += 1
            except Exception as e:
                logger.error(f"替换图片 {img_name} 失败: {str(e)}")

        logger.info(f"成功替换 {replaced_count} 张图片")

        output_path = tempfile.mktemp(suffix='.xlsx')
        logger.info(f"开始重新打包文件到: {output_path}")

        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zipf:
            for root, dirs, files in os.walk(temp_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, temp_dir)
                    arcname = arcname.replace('\\', '/')
                    zipf.write(file_path, arcname)

        logger.info(f"文件重新打包完成: {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"替换Excel图片时出错: {str(e)}", exc_info=True)
        raise Exception(f"替换Excel图片失败: {str(e)}")


def add_watermark_to_excel_images(file_path, watermark_text, position="diagonal", opacity=0.5):
    """
    为Excel文件中的所有图片添加水印

    Args:
        file_path: Excel文件路径
        watermark_text: 水印文字
        position: 水印位置 (center/corner/diagonal)
        opacity: 透明度 (0.0-1.0)

    Returns:
        tuple: (新Excel文件路径, 成功数量, 失败数量)
    """
    temp_dir = None

    try:
        images, temp_dir = extract_drawings_from_excel(file_path)

        if not images:
            raise Exception("Excel文件中没有找到图片")

        modified_images = {}
        success_count = 0
        error_count = 0

        logger.info(f"开始为 {len(images)} 张图片添加水印")

        for img_name, img_data in images.items():
            try:
                watermarked_img = add_watermark_to_image(
                    img_data,
                    watermark_text,
                    position,
                    opacity
                )
                modified_images[img_name] = watermarked_img
                success_count += 1
                logger.info(f"✓ 成功处理图片: {img_name}")
            except Exception as e:
                logger.error(f"✗ 处理图片 {img_name} 时出错: {str(e)}")
                modified_images[img_name] = img_data
                error_count += 1

        output_path = replace_images_in_excel(temp_dir, modified_images)

        if temp_dir and os.path.exists(temp_dir):
            import shutil
            shutil.rmtree(temp_dir)
            logger.info("已清理临时目录")

        return output_path, success_count, error_count

    except Exception as e:
        logger.error(f"处理Excel文件时出错: {str(e)}", exc_info=True)
        if temp_dir and os.path.exists(temp_dir):
            import shutil
            try:
                shutil.rmtree(temp_dir)
            except Exception as cleanup_error:
                logger.error(f"清理临时目录失败: {cleanup_error}")
        raise


def add_background_image_to_excel(excel_path, image_path, output_path=None,
                                  position="center", opacity=0.5, scale=1.0,
                                  offset_x=0, offset_y=0):
    """
    为Excel文件添加背景图片(使用openpyxl)

    Args:
        excel_path: Excel文件路径
        image_path: 背景图片路径
        output_path: 输出文件路径(可选)
        position: 位置模式 (center/tile/stretch/fit)
        opacity: 透明度 (0.0-1.0)
        scale: 缩放比例 (默认1.0)
        offset_x: 水平偏移 (-100到100)
        offset_y: 垂直偏移 (-100到100)

    Returns:
        str: 输出文件路径
    """
    # 注意: openpyxl相关导入已在模块顶部定义
    try:
        logger.info(f"开始添加背景图片, 位置模式: {position}, 透明度: {opacity}, 缩放: {scale}")

        # 加载Excel文件
        wb = openpyxl.load_workbook(excel_path)
        logger.info(f"成功加载工作簿,包含 {len(wb.sheetnames)} 个工作表")

        # 处理图片
        pil_img = PILImage.open(image_path)

        # 应用透明度
        if opacity < 1.0:
            if pil_img.mode != 'RGBA':
                pil_img = pil_img.convert('RGBA')
            alpha = pil_img.split()[3]
            alpha = alpha.point(lambda p: int(p * opacity))
            pil_img.putalpha(alpha)

        # 应用缩放
        if scale != 1.0:
            new_width = int(pil_img.width * scale)
            new_height = int(pil_img.height * scale)
            pil_img = pil_img.resize((new_width, new_height), PILImage.Resampling.LANCZOS)

        # 预提取图片数据，为所有工作表和所有位置模式提供独立数据源
        img_byte_arr = BytesIO()
        pil_img.save(img_byte_arr, format='PNG')
        base_img_data = img_byte_arr.getvalue()
        logger.info(f"已预提取背景图片数据，大小: {len(base_img_data)} bytes")

        # 计算图片尺寸(以Excel单元格单位)
        img_width_pixels = pil_img.width
        img_height_pixels = pil_img.height
        col_width_units = 8
        row_height_units = 15
        img_cols = max(1, int(img_width_pixels / col_width_units))
        img_rows = max(1, int(img_height_pixels / row_height_units))

        # 为每个工作表添加背景
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]

            # 获取工作表实际数据范围
            max_row = ws.max_row if ws.max_row > 1 else 100
            max_col = ws.max_column if ws.max_column > 1 else 10

            logger.info(f"处理工作表 '{sheet_name}': {max_row}行 x {max_col}列")

            if position == "center":
                # 修复：为每个工作表创建独立的 BytesIO 对象
                img_buffer = BytesIO(base_img_data)
                _add_centered_background(ws, img_buffer, img_cols, img_rows, max_row, max_col)
                logger.info(f"工作表 '{sheet_name}' 居中背景已添加")
            elif position == "tile":
                # 修复：为每个工作表传递 base_img_data，内部处理
                _add_tiled_background(ws, base_img_data, img_cols, img_rows, max_row, max_col, offset_x, offset_y)
                logger.info(f"工作表 '{sheet_name}' 平铺背景已添加")
            elif position == "stretch":
                # 修复：为每个工作表创建独立的 BytesIO 对象
                img_buffer = BytesIO(base_img_data)
                _add_stretched_background(ws, img_buffer, max_row, max_col)
                logger.info(f"工作表 '{sheet_name}' 拉伸背景已添加")
            elif position == "fit":
                # 修复：为每个工作表创建独立的 BytesIO 对象
                img_buffer = BytesIO(base_img_data)
                _add_fitted_background(ws, img_buffer, img_cols, img_rows, max_row, max_col)
                logger.info(f"工作表 '{sheet_name}' 适应背景已添加")
            else:
                logger.warning(f"未知的位置模式: {position}, 使用默认居中模式")
                img_buffer = BytesIO(base_img_data)
                _add_centered_background(ws, img_buffer, img_cols, img_rows, max_row, max_col)

        # 保存文件
        if output_path is None:
            output_path = tempfile.mktemp(suffix='.xlsx')

        wb.save(output_path)
        logger.info(f"背景图片添加完成, 文件已保存到: {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"添加背景图片失败: {str(e)}", exc_info=True)
        raise Exception(f"添加背景图片失败: {str(e)}")


def _add_centered_background(ws, img_byte_arr, img_cols, img_rows, max_row, max_col):
    """添加居中的单张背景图片

    Args:
        ws: 工作表对象
        img_byte_arr: BytesIO 对象（已包含图片数据，无需 seek）
        img_cols: 图片占用的列数
        img_rows: 图片占用的行数
        max_row: 工作表最大行数
        max_col: 工作表最大列数
    """
    center_row = max(1, max_row // 2 - img_rows // 2)
    center_col = max(1, max_col // 2 - img_cols // 2)
    # img_byte_arr 已经是新的 BytesIO 对象，指针在开头，无需 seek
    img = OpenpyxlImage(img_byte_arr)
    img.anchor = get_column_letter(center_col) + str(center_row)
    ws.add_image(img)


def _add_tiled_background(ws, base_img_data, img_cols, img_rows, max_row, max_col, offset_x, offset_y):
    """添加平铺的背景图片

    Args:
        ws: 工作表对象
        base_img_data: 预提取的图片字节数据
        img_cols: 图片占用的列数
        img_rows: 图片占用的行数
        max_row: 工作表最大行数
        max_col: 工作表最大列数
        offset_x: 水平偏移 (-100到100)
        offset_y: 垂直偏移 (-100到100)
    """
    row_step = max(img_rows + 1, 5)
    col_step = max(img_cols + 1, 4)

    # 计算偏移
    start_col_offset = int((offset_x / 100) * col_step)
    start_row_offset = int((offset_y / 100) * row_step)

    tile_count = 0
    # 在循环中为每个位置创建独立的 BytesIO 对象
    for row in range(1 + start_row_offset, max_row + 1, row_step):
        for col in range(1 + start_col_offset, max_col + 1, col_step):
            img_buffer = BytesIO(base_img_data)
            img_copy = OpenpyxlImage(img_buffer)
            cell_ref = f"{get_column_letter(col)}{row}"
            img_copy.anchor = cell_ref
            ws.add_image(img_copy)
            tile_count += 1

    logger.debug(f"平铺背景添加了 {tile_count} 个图片实例")


def _add_stretched_background(ws, img_byte_arr, max_row, max_col):
    """添加拉伸填充的背景图片(单张大图)

    Args:
        ws: 工作表对象
        img_byte_arr: BytesIO 对象（已包含图片数据，无需 seek）
        max_row: 工作表最大行数
        max_col: 工作表最大列数
    """
    # img_byte_arr 已经是新的 BytesIO 对象，指针在开头，无需 seek
    img = OpenpyxlImage(img_byte_arr)
    img.anchor = get_column_letter(1) + '1'
    ws.add_image(img)


def _add_fitted_background(ws, img_byte_arr, img_cols, img_rows, max_row, max_col):
    """添加适应大小的背景图片(保持比例)

    Args:
        ws: 工作表对象
        img_byte_arr: BytesIO 对象（已包含图片数据，无需 seek）
        img_cols: 图片占用的列数
        img_rows: 图片占用的行数
        max_row: 工作表最大行数
        max_col: 工作表最大列数
    """
    # 计算适应的缩放比例
    scale_row = max_row / img_rows
    scale_col = max_col / img_cols
    scale = min(scale_row, scale_col) * 0.9  # 留10%边距

    scaled_cols = int(img_cols * scale)
    scaled_rows = int(img_rows * scale)

    center_row = max(1, max_row // 2 - scaled_rows // 2)
    center_col = max(1, max_col // 2 - scaled_cols // 2)

    # img_byte_arr 已经是新的 BytesIO 对象，指针在开头，无需 seek
    img = OpenpyxlImage(img_byte_arr)
    img.anchor = get_column_letter(center_col) + str(center_row)
    ws.add_image(img)
