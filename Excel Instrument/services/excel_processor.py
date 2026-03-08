"""
Excel 处理服务 - 核心业务逻辑抽象层

提供统一的Excel处理接口,封装常见操作,确保性能和可维护性
"""

import logging
import os
from typing import Optional, List, Dict, Any, Callable, Tuple
from contextlib import contextmanager
from io import BytesIO
from dataclasses import dataclass
from enum import Enum
import time

import openpyxl
from openpyxl.drawing.image import Image as OpenpyxlImage
from openpyxl.utils import get_column_letter
import pandas as pd
import requests
from PIL import Image as PILImage

from utils.temp_file_manager import temp_file

logger = logging.getLogger(__name__)


class ProcessingStatus(Enum):
    """处理状态枚举"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"


@dataclass
class ProcessingResult:
    """处理结果数据类"""
    status: ProcessingStatus
    success_count: int = 0
    error_count: int = 0
    total_count: int = 0
    errors: List[str] = None
    warnings: List[str] = None
    metadata: Dict[str, Any] = None
    processing_time: float = 0.0

    def __post_init__(self):
        if self.errors is None:
            self.errors = []
        if self.warnings is None:
            self.warnings = []
        if self.metadata is None:
            self.metadata = {}

    def to_dict(self):
        """转换为字典"""
        return {
            "status": self.status.value,
            "success_count": self.success_count,
            "error_count": self.error_count,
            "total_count": self.total_count,
            "errors": self.errors,
            "warnings": self.warnings,
            "metadata": self.metadata,
            "processing_time": self.processing_time
        }


class ExcelProcessor:
    """
    Excel 处理器 - 核心业务逻辑类

    封装所有Excel操作,提供统一的接口
    """

    def __init__(self,
                 max_file_size: int = 100 * 1024 * 1024,
                 request_timeout: int = 10,
                 max_retries: int = 3,
                 progress_callback: Optional[Callable[[int, int], None]] = None):
        """
        初始化处理器

        Args:
            max_file_size: 最大文件大小(字节)
            request_timeout: 请求超时时间(秒)
            max_retries: 最大重试次数
            progress_callback: 进度回调函数(current, total)
        """
        self.max_file_size = max_file_size
        self.request_timeout = request_timeout
        self.max_retries = max_retries
        self.progress_callback = progress_callback

        logger.info(f"初始化Excel处理器: 最大文件={max_file_size/1024/1024:.1f}MB, "
                   f"超时={request_timeout}s, 重试={max_retries}次")

    def validate_file(self, file_path: str, supported_extensions: List[str]) -> Tuple[bool, Optional[str]]:
        """
        验证文件

        Args:
            file_path: 文件路径
            supported_extensions: 支持的扩展名列表(如 ['.xlsx', '.xls'])

        Returns:
            (是否有效, 错误信息)
        """
        if not os.path.exists(file_path):
            return False, f"文件不存在: {file_path}"

        # 检查文件大小
        file_size = os.path.getsize(file_path)
        if file_size > self.max_file_size:
            return False, f"文件过大: {file_size/1024/1024:.2f}MB (最大: {self.max_file_size/1024/1024:.2f}MB)"

        # 检查文件扩展名
        file_ext = os.path.splitext(file_path)[1].lower()
        if file_ext not in supported_extensions:
            return False, f"不支持的文件类型: {file_ext} (支持: {', '.join(supported_extensions)})"

        return True, None

    @contextmanager
    def load_workbook(self, file_path: str):
        """
        加载Excel工作簿(上下文管理器)

        Args:
            file_path: 文件路径

        Yields:
            openpyxl.Workbook: 工作簿对象

        Raises:
            Exception: 文件损坏或无法打开
        """
        wb = None
        try:
            logger.info(f"加载工作簿: {file_path}")
            wb = openpyxl.load_workbook(file_path)
            logger.info(f"成功加载, 包含 {len(wb.sheetnames)} 个工作表: {wb.sheetnames}")
            yield wb
        except Exception as e:
            logger.error(f"加载工作簿失败: {file_path}, 错误: {str(e)}")
            raise Exception(f"无法打开Excel文件: {str(e)}")
        finally:
            # 不需要显式关闭,openpyxl会自动管理
            pass

    def is_url(self, text: Any) -> bool:
        """
        判断是否为URL

        Args:
            text: 待判断的文本

        Returns:
            bool: 是否为有效URL
        """
        if not isinstance(text, str):
            return False

        text = text.strip()
        if not text:
            return False

        # 简单URL判断
        return text.startswith(('http://', 'https://'))

    def download_image(self, url: str, timeout: Optional[int] = None) -> Optional[bytes]:
        """
        下载图片(带重试机制)

        Args:
            url: 图片URL
            timeout: 超时时间(秒),默认使用实例配置

        Returns:
            bytes: 图片数据,失败返回None
        """
        if timeout is None:
            timeout = self.request_timeout

        for attempt in range(self.max_retries):
            try:
                logger.debug(f"尝试下载图片 (第{attempt+1}次): {url}")
                response = requests.get(url, timeout=timeout)
                response.raise_for_status()
                return response.content
            except requests.exceptions.Timeout:
                logger.warning(f"下载超时 (第{attempt+1}次): {url}")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)  # 指数退避
                continue
            except requests.exceptions.RequestException as e:
                logger.warning(f"下载失败 (第{attempt+1}次): {url}, 错误: {str(e)}")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)
                continue

        logger.error(f"下载图片失败(已重试{self.max_retries}次): {url}")
        return None

    def process_url_to_image(self,
                            input_path: str,
                            output_path: str,
                            column_index: int = 1,
                            img_width: int = 100,
                            img_height: int = 100,
                            max_urls_per_file: int = 1000) -> ProcessingResult:
        """
        将Excel中的URL转换为图片嵌入

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            column_index: 目标列索引(从1开始)
            img_width: 图片宽度
            img_height: 图片高度
            max_urls_per_file: 单文件最大URL数量

        Returns:
            ProcessingResult: 处理结果
        """
        start_time = time.time()
        result = ProcessingResult(status=ProcessingStatus.PENDING)

        try:
            logger.info(f"开始处理URL转图片: {input_path}, 列={column_index}, "
                       f"尺寸={img_width}x{img_height}")

            with self.load_workbook(input_path) as wb:
                success_count = 0
                error_count = 0
                total_count = 0
                errors = []

                for sheet_name in wb.sheetnames:
                    ws = wb[sheet_name]
                    col_letter = get_column_letter(column_index)

                    for row in range(1, ws.max_row + 1):
                        cell = ws.cell(row=row, column=column_index)
                        url = cell.value

                        if not self.is_url(url):
                            continue

                        total_count += 1

                        # 限制单文件URL数量
                        if total_count > max_urls_per_file:
                            warning = f"URL数量超过限制({max_urls_per_file}), 停止处理"
                            logger.warning(warning)
                            result.warnings.append(warning)
                            break

                        # 下载图片
                        img_data = self.download_image(url)
                        if img_data is None:
                            error_count += 1
                            errors.append(f"下载失败: {url} (工作表: {sheet_name}, 单元格: {col_letter}{row})")
                            continue

                        try:
                            # 处理图片
                            pil_img = PILImage.open(BytesIO(img_data))
                            pil_img = pil_img.convert("RGB")
                            pil_img = pil_img.resize((img_width, img_height))

                            # 保存到BytesIO
                            output_buffer = BytesIO()
                            pil_img.save(output_buffer, format='JPEG')
                            output_buffer.seek(0)

                            # 创建openpyxl图片对象
                            img = OpenpyxlImage(output_buffer)
                            img.width = img_width
                            img.height = img_height

                            # 嵌入到Excel
                            cell.value = None
                            img.anchor = f"{col_letter}{row}"
                            ws.add_image(img)

                            success_count += 1

                            # 进度回调
                            if self.progress_callback:
                                self.progress_callback(total_count, success_count + error_count)

                        except Exception as e:
                            error_count += 1
                            error_msg = f"处理图片失败: {url} (工作表: {sheet_name}, 单元格: {col_letter}{row}), 错误: {str(e)}"
                            logger.error(error_msg)
                            errors.append(error_msg)

                # 保存结果
                wb.save(output_path)
                logger.info(f"保存成功: {output_path}")

            # 设置结果
            result.status = ProcessingStatus.COMPLETED if error_count == 0 else ProcessingStatus.PARTIAL
            result.success_count = success_count
            result.error_count = error_count
            result.total_count = total_count
            result.errors = errors
            result.processing_time = time.time() - start_time

            logger.info(f"处理完成: 成功={success_count}, 失败={error_count}, 耗时={result.processing_time:.2f}s")

        except Exception as e:
            result.status = ProcessingStatus.FAILED
            result.errors.append(f"处理失败: {str(e)}")
            logger.exception("URL转图片处理失败")

        return result

    def process_find_replace(self,
                            input_path: str,
                            output_path: str,
                            search_text: str,
                            replace_text: str,
                            sheet_name: Optional[str] = None,
                            match_case: bool = False,
                            replace_formulas: bool = False) -> ProcessingResult:
        """
        查找替换功能

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            search_text: 查找文本
            replace_text: 替换文本
            sheet_name: 工作表名称(空表示所有)
            match_case: 是否区分大小写
            replace_formulas: 是否替换公式中的内容

        Returns:
            ProcessingResult: 处理结果
        """
        start_time = time.time()
        result = ProcessingResult(status=ProcessingStatus.PENDING)

        try:
            logger.info(f"开始查找替换: {input_path}, 查找={search_text}, 替换={replace_text}")

            with self.load_workbook(input_path) as wb:
                replace_count = 0
                protected_formula_count = 0

                sheets_to_process = [sheet_name] if sheet_name else wb.sheetnames

                for sheet in sheets_to_process:
                    if sheet not in wb.sheetnames:
                        logger.warning(f"工作表不存在: {sheet}")
                        continue

                    ws = wb[sheet]
                    logger.info(f"处理工作表: {sheet}")

                    for row in ws.iter_rows():
                        for cell in row:
                            if cell.value is None:
                                continue

                            # 跳过公式(如果replace_formulas=False)
                            if not replace_formulas and cell.data_type == 'f':
                                protected_formula_count += 1
                                continue

                            cell_value = str(cell.value)

                            # 查找替换
                            if match_case:
                                if search_text in cell_value:
                                    new_value = cell_value.replace(search_text, replace_text)
                                    cell.value = new_value
                                    replace_count += 1
                            else:
                                if search_text.lower() in cell_value.lower():
                                    new_value = cell_value.replace(search_text, replace_text)
                                    cell.value = new_value
                                    replace_count += 1

                # 保存结果
                wb.save(output_path)
                logger.info(f"保存成功: {output_path}")

            # 设置结果
            result.status = ProcessingStatus.COMPLETED
            result.success_count = replace_count
            result.total_count = replace_count
            result.processing_time = time.time() - start_time

            if protected_formula_count > 0:
                result.warnings.append(f"跳过 {protected_formula_count} 个公式单元格(受保护)")

            logger.info(f"替换完成: 替换={replace_count}次, 跳过公式={protected_formula_count}个, "
                       f"耗时={result.processing_time:.2f}s")

        except Exception as e:
            result.status = ProcessingStatus.FAILED
            result.errors.append(f"查找替换失败: {str(e)}")
            logger.exception("查找替换处理失败")

        return result

    def process_remove_duplicates(self,
                                input_path: str,
                                output_path: str,
                                duplicate_columns: Optional[List[str]] = None,
                                keep_first: bool = True) -> ProcessingResult:
        """
        删除重复行

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            duplicate_columns: 比较列名列表(空表示整行比较)
            keep_first: 是否保留第一条

        Returns:
            ProcessingResult: 处理结果
        """
        start_time = time.time()
        result = ProcessingResult(status=ProcessingStatus.PENDING)

        try:
            logger.info(f"开始删除重复行: {input_path}")

            # 使用pandas处理大数据
            df = pd.read_excel(input_path, engine='openpyxl')
            original_count = len(df)

            # 删除重复行
            subset = duplicate_columns if duplicate_columns else None
            df_cleaned = df.drop_duplicates(subset=subset, keep='first' if keep_first else 'last')

            # 保存
            df_cleaned.to_excel(output_path, index=False, engine='openpyxl')

            removed_count = original_count - len(df_cleaned)

            # 设置结果
            result.status = ProcessingStatus.COMPLETED
            result.success_count = removed_count
            result.total_count = original_count
            result.metadata['remaining_count'] = len(df_cleaned)
            result.processing_time = time.time() - start_time

            logger.info(f"删除重复行完成: 原始={original_count}行, 删除={removed_count}行, "
                       f"剩余={len(df_cleaned)}行, 耗时={result.processing_time:.2f}s")

        except Exception as e:
            result.status = ProcessingStatus.FAILED
            result.errors.append(f"删除重复行失败: {str(e)}")
            logger.exception("删除重复行处理失败")

        return result


# 单例实例
_processor_instance = None

def get_processor(max_file_size: int = 100 * 1024 * 1024,
                request_timeout: int = 10,
                max_retries: int = 3,
                progress_callback: Optional[Callable[[int, int], None]] = None) -> ExcelProcessor:
    """
    获取Excel处理器实例(单例模式)

    Args:
        max_file_size: 最大文件大小
        request_timeout: 请求超时时间
        max_retries: 最大重试次数
        progress_callback: 进度回调

    Returns:
        ExcelProcessor: 处理器实例
    """
    global _processor_instance

    if _processor_instance is None:
        _processor_instance = ExcelProcessor(
            max_file_size=max_file_size,
            request_timeout=request_timeout,
            max_retries=max_retries,
            progress_callback=progress_callback
        )

    return _processor_instance
