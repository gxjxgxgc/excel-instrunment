from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
from config import Config
from auth.models import db, bcrypt
from auth.utils import jwt
from auth.routes import auth_bp
from monitoring import setup_metrics, setup_sentry
import pandas as pd
import openpyxl
from openpyxl.drawing.image import Image as OpenpyxlImage
from openpyxl.utils import get_column_letter
from docx import Document
from PIL import Image as PILImage, ImageDraw, ImageFont
from io import BytesIO
import os
import tempfile
import zipfile
import shutil
import logging
import requests
import re

# 导入服务层
from services import get_processor, get_business_service, ProcessingStatus
from services.watermark_service import add_watermark_to_excel_images, add_background_image_to_excel

def is_url(text):
    """简单判断是否为 URL"""
    if not isinstance(text, str):
        return False
    url_pattern = re.compile(
        r'^https?://'
        r'(?:(?:[A-Z0-9](?:[A-Z0-9]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'
        r'localhost|'
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'
        r'(?::\d+)?'
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return url_pattern.match(text) is not None

app = Flask(__name__)
app.config.from_object(Config)

CORS(app)

db.init_app(app)
bcrypt.init_app(app)
jwt.init_app(app)

app.register_blueprint(auth_bp, url_prefix='/api/auth')

setup_sentry()
setup_metrics(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app.config['MAX_CONTENT_LENGTH'] = Config.MAX_CONTENT_LENGTH

@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# 静态文件服务
@app.route('/')
def index():
    """主页 - 返回index.html"""
    return send_file('index.html')

@app.route('/<path:path>')
def serve_static(path):
    """静态文件服务"""
    return send_file(path)

@app.route('/template_example_complete.xlsx')
def download_template_file():
    """提供模板文件下载"""
    try:
        template_path = os.path.join(app.root_path, 'template_example_complete.xlsx')
        if os.path.exists(template_path):
            return send_file(template_path,
                            as_attachment=True,
                            download_name='template_example_complete.xlsx',
                            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        else:
            logger.warning(f"模板文件不存在: {template_path}")
            return jsonify({'error': '模板文件不存在'}), 404
    except Exception as e:
        logger.error(f"下载模板文件时出错: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    """健康检查接口"""
    return jsonify({
        "status": "healthy",
        "service": "Excel工具箱",
        "version": "2.7.10.3"
    })

# 临时文件跟踪和清理机制
temp_files_to_cleanup = set()

@app.route('/cleanup-temp-files', methods=['POST'])
def cleanup_temp_files():
    """手动清理临时文件的接口"""
    global temp_files_to_cleanup

    cleaned = 0
    for file_path in list(temp_files_to_cleanup):
        try:
            if os.path.exists(file_path):
                os.unlink(file_path)
                cleaned += 1
                logger.info(f"已清理临时文件: {file_path}")
        except Exception as e:
            logger.warning(f"清理临时文件失败 {file_path}: {str(e)}")

    temp_files_to_cleanup.clear()
    return jsonify({"cleaned": cleaned, "message": f"已清理 {cleaned} 个临时文件"})

# 添加定期清理任务
import threading
import time

def cleanup_temp_files_thread():
    """后台线程定期清理临时文件"""
    global temp_files_to_cleanup
    while True:
        time.sleep(3600)  # 每小时清理一次
        for file_path in list(temp_files_to_cleanup):
            try:
                # 只清理超过1小时的文件
                if os.path.exists(file_path):
                    file_age = time.time() - os.path.getctime(file_path)
                    if file_age > 3600:
                        os.unlink(file_path)
                        temp_files_to_cleanup.discard(file_path)
                        logger.info(f"自动清理临时文件: {file_path}")
            except Exception as e:
                logger.warning(f"自动清理失败 {file_path}: {str(e)}")

def cleanup_on_startup():
    """服务器启动时清理所有残留的临时文件"""
    import glob
    import tempfile as tmp_module
    
    temp_dir = tmp_module.gettempdir()
    patterns = ['*.xlsx', '*.docx', '*.xls']
    
    cleaned_count = 0
    for pattern in patterns:
        for file_path in glob.glob(os.path.join(temp_dir, pattern)):
            try:
                # 清理超过1天的临时文件
                file_age = time.time() - os.path.getctime(file_path)
                if file_age > 86400:  # 24小时
                    os.unlink(file_path)
                    cleaned_count += 1
                    logger.info(f"启动时清理旧临时文件: {file_path}")
            except Exception as e:
                logger.warning(f"启动时清理失败 {file_path}: {str(e)}")
    
    logger.info(f"启动清理完成，共清理 {cleaned_count} 个旧临时文件")

def text_to_watermark_image(text, font_size=36, color="#888888", opacity=0.5, rotation=45):
    try:
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            try:
                font = ImageFont.truetype("simhei.ttf", font_size)
            except:
                font = ImageFont.load_default()

        temp_img = PILImage.new('RGBA', (1, 1), (255, 255, 255, 0))
        temp_draw = ImageDraw.Draw(temp_img)
        bbox = temp_draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        padding = 20
        img_width = text_width + padding * 2
        img_height = text_height + padding * 2
        image = PILImage.new('RGBA', (img_width, img_height), (255, 255, 255, 0))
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

    except Exception as e:
        logger.error(f"文字转图片失败: {str(e)}")
        raise Exception(f"生成水印图片失败: {str(e)}")

def insert_watermark_to_excel(workbook, watermark_img_data, position='diagonal', opacity=0.5, scale=1.0):
    try:
        pil_img = PILImage.open(BytesIO(watermark_img_data))
        if opacity < 1.0 and pil_img.mode == 'RGBA':
            alpha = pil_img.split()[3]
            alpha = alpha.point(lambda p: int(p * opacity))
            pil_img.putalpha(alpha)

        if scale != 1.0:
            new_width = int(pil_img.width * scale)
            new_height = int(pil_img.height * scale)
            pil_img = pil_img.resize((new_width, new_height), PILImage.Resampling.LANCZOS)

        # 预提取图片数据，为所有工作表和所有位置模式提供独立数据源
        img_byte_arr = BytesIO()
        pil_img.save(img_byte_arr, format='PNG')
        base_img_data = img_byte_arr.getvalue()
        logger.info(f"已预提取图片数据，大小: {len(base_img_data)} bytes")

        img_width_pixels = pil_img.width
        img_height_pixels = pil_img.height

        col_width_units = 8
        row_height_units = 15

        img_cols = max(1, int(img_width_pixels / col_width_units))
        img_rows = max(1, int(img_height_pixels / row_height_units))

        # 遍历所有工作表
        for sheet_name in workbook.sheetnames:
            ws = workbook[sheet_name]

            max_row = ws.max_row if ws.max_row > 1 else 100
            max_col = ws.max_column if ws.max_column > 1 else 10
            logger.info(f"处理工作表 '{sheet_name}': {max_row}行 x {max_col}列")

            if position == 'center':
                # 修复：为每个工作表创建独立的 BytesIO 和 OpenpyxlImage 对象
                center_row = max(1, max_row // 2 - img_rows // 2)
                center_col = max(1, max_col // 2 - img_cols // 2)
                cell_ref = get_column_letter(center_col) + str(center_row)

                # 使用预提取的数据创建独立的 BytesIO 对象
                img_buffer = BytesIO(base_img_data)
                img = OpenpyxlImage(img_buffer)
                img.anchor = cell_ref
                ws.add_image(img)
                logger.info(f"工作表 '{sheet_name}' 中心水印已添加到: {cell_ref}")

            elif position == 'repeat':
                # 修复：预提取图片数据，避免在循环中重复保存同一PIL Image对象
                row_step = max(img_rows + 1, 5)    # 行间距，最小5行
                col_step = max(img_cols + 1, 4)    # 列间距，最小4列

                repeat_count = 0
                # 遍历所有单元格位置
                for row in range(1, max_row + 1, row_step):
                    for col in range(1, max_col + 1, col_step):
                        cell_ref = f"{get_column_letter(col)}{row}"
                        # 使用预提取的数据创建独立的 BytesIO 对象
                        img_buffer = BytesIO(base_img_data)
                        img_copy = OpenpyxlImage(img_buffer)
                        img_copy.anchor = cell_ref
                        ws.add_image(img_copy)
                        repeat_count += 1
                logger.info(f"工作表 '{sheet_name}' 重复水印已添加 {repeat_count} 个")

            elif position == 'diagonal':
                # 修复：预提取图片数据，避免在循环中重复保存同一PIL Image对象
                step = max(img_cols, img_rows) + 2

                diagonal_count = 0
                for offset in range(0, max(max_row, max_col), step):
                    row = offset + 1
                    col = offset + 1
                    if row <= max_row and col <= max_col:
                        cell_ref = f"{get_column_letter(col)}{row}"
                        # 使用预提取的数据创建独立的 BytesIO 对象
                        img_buffer = BytesIO(base_img_data)
                        img_copy = OpenpyxlImage(img_buffer)
                        img_copy.anchor = cell_ref
                        ws.add_image(img_copy)
                        diagonal_count += 1
                logger.info(f"工作表 '{sheet_name}' 对角水印已添加 {diagonal_count} 个")

        return workbook

    except Exception as e:
        logger.error(f"插入水印失败: {str(e)}", exc_info=True)
        raise Exception(f"插入水印到Excel失败: {str(e)}")

@app.route('/insert-watermark', methods=['POST'])
def insert_watermark_to_excel_api():
    from flask_jwt_extended import jwt_required
    from monitoring import track_excel_operation
    
    input_path = None
    output_path = None

    try:
        logger.info("=== 开始处理Excel水印插入请求 ===")

        if 'file' not in request.files:
            return jsonify({"error": "未提供Excel文件"}), 400

        excel_file = request.files['file']
        if excel_file.filename == '':
            return jsonify({"error": "未选择Excel文件"}), 400

        watermark_type = request.form.get('watermark_type', 'text')
        logger.info(f"水印类型: {watermark_type}")

        file_ext = excel_file.filename.lower()
        if not file_ext.endswith(('.xlsx', '.xls', '.xlsm')):
            logger.warning(f"不支持的文件类型: {excel_file.filename}")
            return jsonify({"error": "只支持Excel文件格式 (.xlsx, .xls, .xlsm)"}), 400

        input_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.xlsx', delete=False)
        input_path = input_file.name
        excel_file.save(input_path)
        input_file.close()
        logger.info(f"文件已保存到临时路径: {input_path}")

        wb = openpyxl.load_workbook(input_path)
        logger.info(f"成功加载工作簿，包含 {len(wb.sheetnames)} 个工作表")

        watermark_img_data = None

        if watermark_type == 'text':
            text = request.form.get('text', 'CONFIDENTIAL')
            font_size = int(request.form.get('font_size', 36))
            color = request.form.get('color', '#888888')
            opacity = float(request.form.get('opacity', 0.5))
            rotation = int(request.form.get('rotation', 45))

            logger.info(f"文字水印参数 - 文字: {text}, 字体: {font_size}px, 颜色: {color}, 透明度: {opacity}, 旋转: {rotation}°")

            watermark_img_data = text_to_watermark_image(
                text=text,
                font_size=font_size,
                color=color,
                opacity=opacity,
                rotation=rotation
            )
        else:
            if 'image_file' not in request.files:
                return jsonify({"error": "未提供水印图片"}), 400

            image_file = request.files['image_file']
            # 修复：重置文件指针到开头，确保能正确读取
            image_file.seek(0)
            watermark_img_data = image_file.read()
            # 修复：再次重置文件指针，防止后续操作时文件流已关闭
            image_file.seek(0)

            # 数据验证：检查图片数据是否有效
            if not watermark_img_data or len(watermark_img_data) < 100:
                logger.error(f"图片数据无效，大小: {len(watermark_img_data) if watermark_img_data else 0}")
                return jsonify({"error": "水印图片数据无效或为空"}), 400

            opacity = float(request.form.get('opacity', 0.5))
            scale = float(request.form.get('scale', 1.0))

            logger.info(f"图片水印参数 - 透明度: {opacity}, 缩放: {scale}")
            logger.info(f"成功读取图片数据，大小: {len(watermark_img_data)} bytes")

        position = request.form.get('position', 'diagonal')
        logger.info(f"水印位置模式: {position}")

        wb = insert_watermark_to_excel(
            workbook=wb,
            watermark_img_data=watermark_img_data,
            position=position,
            opacity=opacity if watermark_type == 'text' else float(request.form.get('opacity', 0.5)),
            scale=scale if watermark_type == 'image' else 1.0
        )

        output_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.xlsx', delete=False)
        output_path = output_file.name
        wb.save(output_path)
        output_file.close()
        logger.info(f"处理后的文件已保存到: {output_path}")

        logger.info("=== Excel水印插入完成 ===")

        # 添加文件清理跟踪
        temp_files_to_cleanup.add(output_path)

        return send_file(
            output_path,
            as_attachment=True,
            download_name=f"watermarked_{excel_file.filename}",
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

    except Exception as e:
        logger.error(f"处理失败: {str(e)}", exc_info=True)
        # 清理可能创建的输出文件（如果发生错误）
        if output_path and os.path.exists(output_path):
            try:
                os.unlink(output_path)
            except:
                pass

        return jsonify({"error": f"处理失败: {str(e)}"}), 500
    
    finally:
        # 只清理输入文件，输出文件由Flask的send_file自动管理
        if input_path and os.path.exists(input_path):
            try:
                os.unlink(input_path)
                logger.info(f"已清理输入临时文件: {input_path}")
            except Exception as e:
                logger.warning(f"清理输入文件失败: {str(e)}")

@app.route('/add-watermark', methods=['POST'])
def add_watermark_to_excel():
    """为Excel文件中的图片添加水印"""
    input_path = None
    output_path = None

    try:
        logger.info("=== 开始处理 Excel 水印请求 ===")

        if 'file' not in request.files:
            logger.warning("请求中没有文件部分")
            return jsonify({"error": "未提供文件"}), 400

        file = request.files['file']
        if file.filename == '':
            logger.warning("文件名为空")
            return jsonify({"error": "未选择文件"}), 400

        # 获取水印参数
        watermark_text = request.form.get('text', 'CONFIDENTIAL')
        position = request.form.get('position', 'diagonal')
        try:
            opacity = float(request.form.get('opacity', 0.3))
        except ValueError:
            opacity = 0.3

        logger.info(f"水印参数 - 文字: {watermark_text}, 位置: {position}, 透明度: {opacity}")
        logger.info(f"处理文件: {file.filename}, 大小: {file.content_length} bytes")

        # 检查文件类型
        file_ext = file.filename.lower()
        if not file_ext.endswith(('.xlsx', '.xls', '.xlsm')):
            logger.warning(f"不支持的文件类型: {file.filename}")
            return jsonify({"error": "只支持Excel文件格式 (.xlsx, .xls, .xlsm)"}), 400

        # 保存上传的文件
        input_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.xlsx', delete=False)
        input_path = input_file.name
        file.save(input_path)
        input_file.close()
        logger.info(f"文件已保存到临时路径: {input_path}")

        # 调用水印服务
        output_path, success_count, error_count = add_watermark_to_excel_images(
            input_path,
            watermark_text,
            position,
            opacity
        )

        logger.info(f"=== 处理完成: 成功 {success_count} 个, 失败 {error_count} 个 ===")

        # 返回处理后的文件
        return send_file(
            output_path,
            as_attachment=True,
            download_name=f"watermarked_{file.filename}",
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

    except Exception as e:
        logger.error(f"处理Excel文件时出错: {str(e)}", exc_info=True)
        return jsonify({"error": f"处理失败: {str(e)}"}), 500

    finally:
        # 清理输入文件
        if input_path and os.path.exists(input_path):
            try:
                os.unlink(input_path)
                logger.info("已清理输入文件")
            except Exception as e:
                logger.error(f"清理输入文件失败: {e}")

        # 清理输出文件
        if output_path and os.path.exists(output_path):
            try:
                os.unlink(output_path)
                logger.info("已清理输出文件")
            except Exception as e:
                logger.error(f"清理输出文件失败: {e}")

@app.route('/remove-background', methods=['POST'])
def remove_background_from_excel():
    """移除Excel文件中的背景图片和单元格背景"""
    from monitoring import track_excel_operation
    from openpyxl.styles import PatternFill

    input_path = None
    output_path = None

    try:
        logger.info("=== 开始处理Excel背景移除请求 ===")

        if 'file' not in request.files:
            return jsonify({"error": "未提供Excel文件"}), 400

        excel_file = request.files['file']
        if excel_file.filename == '':
            return jsonify({"error": "未选择Excel文件"}), 400

        file_ext = excel_file.filename.lower()
        if not file_ext.endswith(('.xlsx', '.xls', '.xlsm')):
            logger.warning(f"不支持的文件类型: {excel_file.filename}")
            return jsonify({"error": "只支持Excel文件格式 (.xlsx, .xls, .xlsm)"}), 400

        input_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.xlsx', delete=False)
        input_path = input_file.name
        excel_file.save(input_path)
        input_file.close()
        logger.info(f"文件已保存到临时路径: {input_path}")

        # 加载工作簿
        wb = openpyxl.load_workbook(input_path)
        logger.info(f"成功加载工作簿，包含 {len(wb.sheetnames)} 个工作表")

        # 遍历所有工作表，移除背景
        for ws in wb.worksheets:
            # 移除工作表背景图片（如果存在）
            if hasattr(ws, 'sheet_properties') and hasattr(ws.sheet_properties, 'tabColor'):
                ws.sheet_properties.tabColor = None

            # 移除单元格背景填充
            no_fill = PatternFill(fill_type=None)
            for row in ws.iter_rows():
                for cell in row:
                    if cell.fill and cell.fill.fill_type != 'none':
                        cell.fill = no_fill

            # 尝试移除绘图（可能包含背景图片）
            if hasattr(ws, '_images'):
                ws._images.clear()
            if hasattr(ws, '_drawings'):
                ws._drawings.clear()

        logger.info("背景移除完成")

        # 保存处理后的文件
        output_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.xlsx', delete=False)
        output_path = output_file.name
        wb.save(output_path)
        output_file.close()
        logger.info(f"处理后的文件已保存到: {output_path}")

        logger.info("=== Excel背景移除完成 ===")

        # 添加文件清理跟踪
        temp_files_to_cleanup.add(output_path)

        return send_file(
            output_path,
            as_attachment=True,
            download_name=f"no_background_{excel_file.filename}",
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

    except Exception as e:
        logger.error(f"处理失败: {str(e)}", exc_info=True)
        # 清理可能创建的输出文件（如果发生错误）
        if output_path and os.path.exists(output_path):
            try:
                os.unlink(output_path)
            except:
                pass

        return jsonify({"error": f"移除背景失败: {str(e)}"}), 500

    finally:
        # 只清理输入文件，输出文件由Flask的send_file自动管理
        if input_path and os.path.exists(input_path):
            try:
                os.unlink(input_path)
                logger.info(f"已清理输入临时文件: {input_path}")
            except Exception as e:
                logger.warning(f"清理输入文件失败: {str(e)}")


@app.route('/add-background', methods=['POST'])
def add_background_to_excel():
    """为Excel文件添加背景图片"""
    input_path = None
    output_path = None
    image_path = None

    try:
        logger.info("=== 开始处理Excel背景添加请求 ===")

        # 验证Excel文件
        if 'file' not in request.files:
            return jsonify({"error": "未提供Excel文件"}), 400

        excel_file = request.files['file']
        if excel_file.filename == '':
            return jsonify({"error": "未选择Excel文件"}), 400

        file_ext = excel_file.filename.lower()
        if not file_ext.endswith(('.xlsx', '.xls', '.xlsm')):
            logger.warning(f"不支持的文件类型: {excel_file.filename}")
            return jsonify({"error": "只支持Excel文件格式 (.xlsx, .xls, .xlsm)"}), 400

        # 验证背景图片
        if 'image_file' not in request.files:
            return jsonify({"error": "未提供背景图片"}), 400

        image_file = request.files['image_file']
        if image_file.filename == '':
            return jsonify({"error": "未选择背景图片"}), 400

        # 获取参数
        position = request.form.get('position', 'center')
        opacity = float(request.form.get('opacity', 0.5))
        scale = float(request.form.get('scale', 1.0))
        offset_x = float(request.form.get('offset_x', 0))
        offset_y = float(request.form.get('offset_y', 0))

        logger.info(f"背景参数 - 位置: {position}, 透明度: {opacity}, 缩放: {scale}, 偏移: ({offset_x}, {offset_y})")

        # 保存Excel文件到临时位置
        input_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.xlsx', delete=False)
        input_path = input_file.name
        excel_file.save(input_path)
        input_file.close()
        logger.info(f"Excel文件已保存到: {input_path}")

        # 保存背景图片到临时位置
        image_ext = os.path.splitext(image_file.filename)[1]
        temp_image_file = tempfile.NamedTemporaryFile(mode='wb', suffix=image_ext, delete=False)
        image_path = temp_image_file.name
        image_file.save(temp_image_file)
        temp_image_file.close()
        logger.info(f"背景图片已保存到: {image_path}")

        # 创建输出文件路径
        output_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.xlsx', delete=False)
        output_path = output_file.name
        output_file.close()

        # 调用水印服务添加背景
        add_background_image_to_excel(
            excel_path=input_path,
            image_path=image_path,
            output_path=output_path,
            position=position,
            opacity=opacity,
            scale=scale,
            offset_x=offset_x,
            offset_y=offset_y
        )

        logger.info(f"处理后的文件已保存到: {output_path}")
        logger.info("=== Excel背景添加完成 ===")

        # 添加文件清理跟踪
        temp_files_to_cleanup.add(output_path)

        return send_file(
            output_path,
            as_attachment=True,
            download_name=f"with_background_{excel_file.filename}",
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

    except Exception as e:
        logger.error(f"处理失败: {str(e)}", exc_info=True)
        # 清理可能创建的输出文件（如果发生错误）
        if output_path and os.path.exists(output_path):
            try:
                os.unlink(output_path)
            except:
                pass

        return jsonify({"error": f"添加背景失败: {str(e)}"}), 500

    finally:
        # 清理输入文件和图片文件
        if input_path and os.path.exists(input_path):
            try:
                os.unlink(input_path)
                logger.info(f"已清理输入临时文件: {input_path}")
            except Exception as e:
                logger.warning(f"清理输入文件失败: {str(e)}")

        if image_path and os.path.exists(image_path):
            try:
                os.unlink(image_path)
                logger.info(f"已清理临时图片文件: {image_path}")
            except Exception as e:
                logger.warning(f"清理图片文件失败: {str(e)}")

@app.route('/convert-to-word', methods=['POST'])
def convert_excel_to_word_pandas():
    from monitoring import track_excel_operation
    
    input_path = None
    output_path = None
    
    try:
        logger.info("收到 Excel 转 Word 请求（pandas 方案）")
        
        if 'file' not in request.files:
            return jsonify({"error": "未提供文件"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "未选择文件"}), 400
        
        if not file.filename.lower().endswith(('.xlsx', '.xls')):
            return jsonify({"error": "仅支持 .xlsx 或 .xls 格式"}), 400
        
        input_file = tempfile.NamedTemporaryFile(mode='wb', suffix=os.path.splitext(file.filename)[1], delete=False)
        input_path = input_file.name
        file.save(input_path)
        input_file.close()
        
        sheet_dict = pd.read_excel(input_path, sheet_name=None, dtype=str)
        logger.info(f"读取到 {len(sheet_dict)} 个工作表: {list(sheet_dict.keys())}")
        
        doc = Document()
        
        for sheet_name, df in sheet_dict.items():
            doc.add_heading(sheet_name, level=1)
            
            if df.empty:
                doc.add_paragraph("(该工作表为空)")
                continue
            
            df = df.fillna("")
            
            table = doc.add_table(rows=df.shape[0] + 1, cols=df.shape[1])
            table.style = 'Table Grid'
            
            for j, column in enumerate(df.columns):
                table.cell(0, j).text = str(column)
                for paragraph in table.cell(0, j).paragraphs:
                    for run in paragraph.runs:
                        run.font.bold = True
            
            for i, (_, row) in enumerate(df.iterrows()):
                for j, value in enumerate(row):
                    table.cell(i + 1, j).text = str(value) if value is not None else ""
            
            if sheet_name != list(sheet_dict.keys())[-1]:
                doc.add_page_break()
        
        output_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.docx', delete=False)
        output_path = output_file.name
        doc.save(output_path)
        output_file.close()
        
        # 清理输入文件
        if input_path and os.path.exists(input_path):
            try:
                os.unlink(input_path)
                logger.info(f"已清理输入临时文件: {input_path}")
            except Exception as e:
                logger.warning(f"清理输入文件失败: {str(e)}")

        # 添加文件清理跟踪
        temp_files_to_cleanup.add(output_path)

        return send_file(
            output_path,
            as_attachment=True,
            download_name=f"{os.path.splitext(file.filename)[0]}_converted.docx",
            mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
        
    except Exception as e:
        logger.exception(f"转换Excel到Word时出错: {str(e)}")

        # 清理可能创建的输出文件（如果发生错误）
        if output_path and os.path.exists(output_path):
            try:
                os.unlink(output_path)
                logger.warning(f"清理错误时创建的输出文件: {output_path}")
            except Exception as cleanup_error:
                logger.warning(f"清理输出文件失败 {output_path}: {str(cleanup_error)}")

        return jsonify({"error": f"转换失败: {str(e)}"}), 500
    
    finally:
        # 只清理输入文件，输出文件由Flask的send_file自动管理
        if input_path and os.path.exists(input_path):
            try:
                os.unlink(input_path)
                logger.info(f"已清理输入临时文件: {input_path}")
            except Exception as e:
                logger.warning(f"清理输入文件失败: {str(e)}")


@app.route('/url-to-image', methods=['POST'])
def convert_url_to_image_in_excel():
    """将 Excel 中的图片 URL 转换为内嵌图片 (优化版 - 使用服务层)"""
    logger.info("收到 Excel 图片 URL 转换请求")

    input_path = None
    output_path = None

    try:
        # 验证请求
        if 'file' not in request.files:
            logger.warning("请求中没有文件部分")
            return jsonify({"error": "未提供文件"}), 400

        file = request.files['file']
        if file.filename == '':
            logger.warning("没有选择文件")
            return jsonify({"error": "未选择文件"}), 400

        # 记录请求信息
        logger.info(f"处理文件: {file.filename}")

        # 检查文件类型
        if not file.filename.lower().endswith('.xlsx'):
            logger.warning(f"不支持的文件类型: {file.filename}")
            return jsonify({"error": "仅支持 .xlsx 格式（openpyxl 不支持 .xls）"}), 400

        # 获取参数
        column_index = request.form.get('column', '1')  # 默认第1列（A）
        try:
            column_index = int(column_index)
            if column_index < 1:
                raise ValueError
        except:
            return jsonify({"error": "列索引必须为正整数"}), 400

        width = request.form.get('width', '100')
        height = request.form.get('height', '100')
        try:
            width = int(width)
            height = int(height)
            if width <= 0 or height <= 0:
                raise ValueError
        except:
            return jsonify({"error": "图片宽高必须为正整数"}), 400

        # 保存上传文件
        input_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.xlsx', delete=False)
        input_path = input_file.name
        file.save(input_path)
        input_file.close()

        # 使用服务层处理
        processor = get_processor(
            request_timeout=10,  # 10秒超时
            max_retries=3  # 最多重试3次
        )

        # 创建输出文件
        output_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.xlsx', delete=False)
        output_path = output_file.name
        output_file.close()

        # 调用服务层处理
        result = processor.process_url_to_image(
            input_path=input_path,
            output_path=output_path,
            column_index=column_index,
            img_width=width,
            img_height=height,
            max_urls_per_file=1000  # 限制单文件最多1000个URL
        )

        # 清理输入文件
        if input_path and os.path.exists(input_path):
            try:
                os.unlink(input_path)
                logger.info(f"已清理输入临时文件: {input_path}")
            except Exception as e:
                logger.warning(f"清理输入文件失败: {str(e)}")

        # 检查处理结果
        if result.status == ProcessingStatus.FAILED:
            return jsonify({
                "error": "转换失败",
                "details": result.errors
            }), 500

        # 添加文件清理跟踪
        temp_files_to_cleanup.add(output_path)

        # 返回文件和结果信息
        response = send_file(
            output_path,
            as_attachment=True,
            download_name=f"images_embedded_{file.filename}",
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

        logger.info(f"URL转图片完成: {result.to_dict()}")

        return response

    except Exception as e:
        logger.exception("URL 转图片失败")
        return jsonify({
            "error": f"转换失败: {str(e)}",
            "details": "服务器内部错误，请检查日志"
        }), 500

    finally:
        # 只清理输入文件，输出文件由Flask的send_file自动管理
        if input_path and os.path.exists(input_path):
            try:
                os.unlink(input_path)
                logger.info(f"已清理输入临时文件: {input_path}")
            except Exception as e:
                logger.warning(f"清理输入文件失败: {str(e)}")


@app.route('/generate-from-template', methods=['POST'])
def generate_from_template():
    """根据模板和数据生成单个Excel文档"""
    from monitoring import track_excel_operation
    import json

    input_path = None
    output_path = None

    try:
        logger.info("=== 开始处理模板生成请求 ===")

        # 验证请求
        if 'template' not in request.files:
            return jsonify({"error": "未提供模板文件"}), 400

        if 'data' not in request.form:
            return jsonify({"error": "未提供数据"}), 400

        template_file = request.files['template']
        if template_file.filename == '':
            return jsonify({"error": "未选择模板文件"}), 400

        data_input = request.form.get('data')
        if not data_input:
            return jsonify({"error": "数据不能为空"}), 400

        # 验证文件类型
        if not template_file.filename.lower().endswith('.xlsx'):
            logger.warning(f"不支持的模板类型: {template_file.filename}")
            return jsonify({"error": "只支持 .xlsx 格式的模板文件"}), 400

        # 解析数据
        try:
            data = json.loads(data_input)
            if not isinstance(data, dict):
                return jsonify({"error": "数据格式错误，应为JSON对象"}), 400
        except json.JSONDecodeError as e:
            logger.error(f"数据解析失败: {str(e)}")
            return jsonify({"error": f"数据格式错误: {str(e)}"}), 400

        logger.info(f"模板文件: {template_file.filename}")
        logger.info(f"数据键: {list(data.keys())}")

        # 保存模板文件
        input_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.xlsx', delete=False)
        input_path = input_file.name
        template_file.save(input_path)
        input_file.close()
        logger.info(f"模板已保存到: {input_path}")

        # 创建输出文件
        output_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.xlsx', delete=False)
        output_path = output_file.name
        output_file.close()

        # 使用业务服务生成文档
        service = get_business_service()
        result = service.generate_from_template(
            template_path=input_path,
            output_path=output_path,
            data=data
        )

        if result.status != ProcessingStatus.COMPLETED:
            error_msg = result.errors[0] if result.errors else "生成失败"
            logger.error(f"生成失败: {error_msg}")
            return jsonify({"error": error_msg}), 500

        # 添加文件清理跟踪
        temp_files_to_cleanup.add(output_path)

        # 获取输出文件名
        output_filename = request.form.get('output_filename', 'generated.xlsx')
        if not output_filename.endswith('.xlsx'):
            output_filename += '.xlsx'

        logger.info("=== 模板生成完成 ===")

        return send_file(
            output_path,
            as_attachment=True,
            download_name=output_filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

    except Exception as e:
        logger.error(f"处理失败: {str(e)}", exc_info=True)
        return jsonify({"error": f"处理失败: {str(e)}"}), 500

    finally:
        # 只清理输入文件，输出文件由Flask的send_file自动管理
        if input_path and os.path.exists(input_path):
            try:
                os.unlink(input_path)
                logger.info(f"已清理输入临时文件: {input_path}")
            except Exception as e:
                logger.warning(f"清理输入文件失败: {str(e)}")


@app.route('/batch-generate-from-template', methods=['POST'])
def batch_generate_from_template():
    """批量生成多个Excel文档并打包为ZIP"""
    from monitoring import track_excel_operation
    import json
    import zipfile

    input_path = None
    output_path = None
    temp_dir = None

    try:
        logger.info("=== 开始处理批量模板生成请求 ===")

        # 验证请求
        if 'template' not in request.files:
            return jsonify({"error": "未提供模板文件"}), 400

        if 'data' not in request.form:
            return jsonify({"error": "未提供数据"}), 400

        template_file = request.files['template']
        if template_file.filename == '':
            return jsonify({"error": "未选择模板文件"}), 400

        data_input = request.form.get('data')
        if not data_input:
            return jsonify({"error": "数据不能为空"}), 400

        # 验证文件类型
        if not template_file.filename.lower().endswith('.xlsx'):
            logger.warning(f"不支持的模板类型: {template_file.filename}")
            return jsonify({"error": "只支持 .xlsx 格式的模板文件"}), 400

        # 解析数据
        try:
            data_list = json.loads(data_input)
            if not isinstance(data_list, list):
                return jsonify({"error": "数据格式错误，应为JSON数组"}), 400

            if len(data_list) == 0:
                return jsonify({"error": "数据列表不能为空"}), 400

            if len(data_list) > 100:
                return jsonify({"error": "批量生成最多支持100个文档"}), 400

        except json.JSONDecodeError as e:
            logger.error(f"数据解析失败: {str(e)}")
            return jsonify({"error": f"数据格式错误: {str(e)}"}), 400

        logger.info(f"模板文件: {template_file.filename}")
        logger.info(f"批量生成数量: {len(data_list)}")

        # 保存模板文件
        input_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.xlsx', delete=False)
        input_path = input_file.name
        template_file.save(input_path)
        input_file.close()
        logger.info(f"模板已保存到: {input_path}")

        # 创建临时输出目录
        temp_dir = tempfile.mkdtemp(prefix='batch_generate_')
        logger.info(f"临时输出目录: {temp_dir}")

        # 使用业务服务批量生成
        service = get_business_service()
        results = service.batch_generate_from_template(
            template_path=input_path,
            output_dir=temp_dir,
            data_list=data_list
        )

        # 统计结果
        success_count = sum(1 for r in results.values() if r.status == ProcessingStatus.COMPLETED)
        failed_count = len(results) - success_count

        logger.info(f"批量生成完成: {success_count}个成功, {failed_count}个失败")

        if success_count == 0:
            return jsonify({
                "error": "所有文档生成失败",
                "details": [r.errors for r in results.values() if r.errors]
            }), 500

        # 创建ZIP文件
        output_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.zip', delete=False)
        output_path = output_file.name
        output_file.close()

        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_name, result in results.items():
                if result.status == ProcessingStatus.COMPLETED:
                    file_path = os.path.join(temp_dir, file_name)
                    if os.path.exists(file_path):
                        zipf.write(file_path, file_name)
                        logger.debug(f"添加到ZIP: {file_name}")

        # 添加文件清理跟踪
        temp_files_to_cleanup.add(output_path)

        logger.info("=== 批量模板生成完成 ===")

        return send_file(
            output_path,
            as_attachment=True,
            download_name='generated_documents.zip',
            mimetype='application/zip'
        )

    except Exception as e:
        logger.error(f"处理失败: {str(e)}", exc_info=True)
        return jsonify({"error": f"处理失败: {str(e)}"}), 500

    finally:
        # 清理输入文件
        if input_path and os.path.exists(input_path):
            try:
                os.unlink(input_path)
                logger.info(f"已清理输入临时文件: {input_path}")
            except Exception as e:
                logger.warning(f"清理输入文件失败: {str(e)}")

        # 清理临时目录
        if temp_dir and os.path.exists(temp_dir):
            try:
                shutil.rmtree(temp_dir)
                logger.info(f"已清理临时目录: {temp_dir}")
            except Exception as e:
                logger.warning(f"清理临时目录失败: {str(e)}")


# ==================== 全局错误处理 ====================

@app.errorhandler(400)
def bad_request(e):
    """处理400错误 - 请求错误"""
    logger.warning(f"400错误: {str(e)} | URL: {request.url}")
    return jsonify({
        "error": "请求错误",
        "message": str(e) if app.debug else "请检查请求参数",
        "url": request.url
    }), 400


@app.errorhandler(404)
def not_found(e):
    """处理404错误 - 接口不存在"""
    logger.warning(f"404错误: {request.url}")
    return jsonify({
        "error": "接口不存在",
        "message": f"请求的路径不存在",
        "url": request.url
    }), 404


@app.errorhandler(405)
def method_not_allowed(e):
    """处理405错误 - 方法不允许"""
    logger.warning(f"405错误: {request.method} {request.url}")
    return jsonify({
        "error": "请求方法不允许",
        "message": f"不支持的HTTP方法: {request.method}",
        "url": request.url,
        "allowed_methods": getattr(e, 'valid_methods', [])
    }), 405


@app.errorhandler(413)
def request_entity_too_large(e):
    """处理413错误 - 文件过大"""
    logger.warning(f"413错误: 文件过大 | URL: {request.url}")
    max_size_mb = app.config.get('MAX_CONTENT_LENGTH', 100 * 1024 * 1024) / (1024 * 1024)
    return jsonify({
        "error": "文件过大",
        "message": f"文件大小不能超过 {max_size_mb:.0f}MB",
        "url": request.url
    }), 413


@app.errorhandler(500)
def internal_server_error(e):
    """处理500错误 - 服务器内部错误"""
    logger.error(f"500错误: {str(e)} | URL: {request.url}", exc_info=True)
    return jsonify({
        "error": "服务器内部错误",
        "message": "服务器处理请求时发生错误",
        "details": str(e) if app.debug else "请联系管理员",
        "url": request.url
    }), 500


@app.errorhandler(Exception)
def handle_exception(e):
    """
    处理所有未捕获的异常
    
    这是最后一道防线,捕获所有未被特定handler处理的异常
    """
    logger.error(f"未处理的异常: {type(e).__name__}: {str(e)} | URL: {request.url}", exc_info=True)
    
    # 生产环境不显示详细错误信息
    if not app.debug:
        return jsonify({
            "error": "服务器错误",
            "message": "处理请求时发生错误,请联系管理员",
            "url": request.url
        }), 500
    
    # 开发环境显示详细错误
    return jsonify({
        "error": "服务器错误",
        "message": str(e),
        "type": type(e).__name__,
        "url": request.url,
        "details": str(e)
    }), 500


if __name__ == '__main__':
    # 启动时清理旧临时文件
    cleanup_on_startup()
    
    # 启动后台清理线程
    cleanup_thread = threading.Thread(target=cleanup_temp_files_thread, daemon=True)
    cleanup_thread.start()
    
    print("启动Excel工具箱服务...")
    print("服务地址: http://localhost:8765")
    print("健康检查: http://localhost:8765/health")
    print("Prometheus指标: http://localhost:8765/metrics")
    print(f"临时文件清理线程已启动 (每小时清理一次)")
    
    app.run(host='0.0.0.0', port=8765, debug=Config.DEBUG)
