"""
业务服务层 - 高级业务逻辑

组合多个基础处理器,实现复杂的业务场景
"""

import logging
import os
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum

import openpyxl
import pandas as pd
from docx import Document

from .excel_processor import ExcelProcessor, ProcessingResult, ProcessingStatus, get_processor

logger = logging.getLogger(__name__)


class BatchProcessingMode(Enum):
    """批量处理模式"""
    WATERMARK = "watermark"
    URL_TO_IMAGE = "url_to_image"
    CONVERT_TO_WORD = "convert_to_word"
    FIND_REPLACE = "find_replace"
    REMOVE_DUPLICATES = "remove_duplicates"


@dataclass
class BatchProcessingConfig:
    """批量处理配置"""
    mode: BatchProcessingMode
    files: List[str]
    output_dir: str
    params: Dict[str, Any]
    max_concurrent: int = 3
    stop_on_error: bool = False

    def to_dict(self):
        """转换为字典"""
        return {
            "mode": self.mode.value,
            "file_count": len(self.files),
            "output_dir": self.output_dir,
            "params": self.params,
            "max_concurrent": self.max_concurrent,
            "stop_on_error": self.stop_on_error
        }


class BusinessService:
    """
    业务服务 - 处理复杂业务场景

    封装常见的业务流程,提供高层接口
    """

    def __init__(self, processor: Optional[ExcelProcessor] = None):
        """
        初始化业务服务

        Args:
            processor: Excel处理器实例(可选,默认使用单例)
        """
        self.processor = processor or get_processor()

    def batch_process_files(self, config: BatchProcessingConfig) -> Dict[str, ProcessingResult]:
        """
        批量处理文件

        Args:
            config: 批量处理配置

        Returns:
            Dict[str, ProcessingResult]: 各文件的处理结果(文件名 -> 结果)
        """
        logger.info(f"开始批量处理: {config.to_dict()}")

        results = {}

        for i, input_path in enumerate(config.files):
            file_name = os.path.basename(input_path)
            output_path = os.path.join(config.output_dir, f"processed_{file_name}")

            logger.info(f"处理文件 {i+1}/{len(config.files)}: {file_name}")

            try:
                # 根据模式选择处理方法
                if config.mode == BatchProcessingMode.URL_TO_IMAGE:
                    result = self.processor.process_url_to_image(
                        input_path=input_path,
                        output_path=output_path,
                        column_index=config.params.get('column', 1),
                        img_width=config.params.get('width', 100),
                        img_height=config.params.get('height', 100)
                    )

                elif config.mode == BatchProcessingMode.FIND_REPLACE:
                    result = self.processor.process_find_replace(
                        input_path=input_path,
                        output_path=output_path,
                        search_text=config.params.get('search_text', ''),
                        replace_text=config.params.get('replace_text', ''),
                        sheet_name=config.params.get('sheet_name'),
                        match_case=config.params.get('match_case', False),
                        replace_formulas=config.params.get('replace_formulas', False)
                    )

                elif config.mode == BatchProcessingMode.REMOVE_DUPLICATES:
                    result = self.processor.process_remove_duplicates(
                        input_path=input_path,
                        output_path=output_path,
                        duplicate_columns=config.params.get('duplicate_columns'),
                        keep_first=config.params.get('keep_first', True)
                    )

                else:
                    result = ProcessingResult(
                        status=ProcessingStatus.FAILED,
                        errors=[f"不支持的处理模式: {config.mode}"]
                    )

                results[file_name] = result

                # 如果配置为遇到错误停止,且当前文件失败,则中断
                if config.stop_on_error and result.status == ProcessingStatus.FAILED:
                    logger.error(f"文件处理失败,停止批量处理: {file_name}")
                    break

            except Exception as e:
                logger.error(f"处理文件异常: {file_name}, 错误: {str(e)}")
                results[file_name] = ProcessingResult(
                    status=ProcessingStatus.FAILED,
                    errors=[f"处理异常: {str(e)}"]
                )

                if config.stop_on_error:
                    break

        # 汇总结果
        self._summarize_batch_results(results)

        return results

    def _summarize_batch_results(self, results: Dict[str, ProcessingResult]):
        """
        汇总批量处理结果

        Args:
            results: 各文件的处理结果
        """
        total_files = len(results)
        success_files = sum(1 for r in results.values() if r.status == ProcessingStatus.COMPLETED)
        partial_files = sum(1 for r in results.values() if r.status == ProcessingStatus.PARTIAL)
        failed_files = sum(1 for r in results.values() if r.status == ProcessingStatus.FAILED)

        total_success = sum(r.success_count for r in results.values())
        total_errors = sum(r.error_count for r in results.values())
        total_time = sum(r.processing_time for r in results.values())

        logger.info("=" * 60)
        logger.info("批量处理汇总:")
        logger.info(f"  总文件数: {total_files}")
        logger.info(f"  成功文件: {success_files}")
        logger.info(f"  部分成功: {partial_files}")
        logger.info(f"  失败文件: {failed_files}")
        logger.info(f"  总成功操作: {total_success}")
        logger.info(f"  总错误数: {total_errors}")
        logger.info(f"  总耗时: {total_time:.2f}秒")
        logger.info(f"  平均耗时: {total_time/total_files:.2f}秒/文件")
        logger.info("=" * 60)

    def merge_excel_files(self,
                        input_files: List[str],
                        output_path: str,
                        merge_mode: str = 'append',
                        header_row: int = 1) -> ProcessingResult:
        """
        合并多个Excel文件

        Args:
            input_files: 输入文件列表
            output_path: 输出文件路径
            merge_mode: 合并模式 ('append'=追加行, 'merge'=合并列)
            header_row: 标题行号

        Returns:
            ProcessingResult: 处理结果
        """
        logger.info(f"开始合并Excel文件: {len(input_files)}个文件, 模式={merge_mode}")

        result = ProcessingResult(status=ProcessingStatus.PENDING)
        dataframes = []
        errors = []

        try:
            # 读取所有文件
            for i, file_path in enumerate(input_files):
                file_name = os.path.basename(file_path)

                try:
                    # 使用pandas读取,指定UTF-8编码
                    df = pd.read_excel(file_path, engine='openpyxl', header=header_row - 1)

                    # 添加来源文件信息
                    df['_source_file'] = file_name

                    dataframes.append(df)
                    logger.info(f"  读取文件 {i+1}/{len(input_files)}: {file_name}, "
                               f"行数={len(df)}, 列数={len(df.columns)}")

                except Exception as e:
                    error_msg = f"读取文件失败: {file_name}, 错误: {str(e)}"
                    logger.error(error_msg)
                    errors.append(error_msg)
                    result.error_count += 1

            # 合并数据
            if not dataframes:
                raise Exception("没有成功读取任何文件")

            if merge_mode == 'append':
                # 追加模式: 所有文件纵向连接
                merged_df = pd.concat(dataframes, ignore_index=True)
            elif merge_mode == 'merge':
                # 合并模式: 按列横向连接
                merged_df = pd.concat(dataframes, axis=1)
            else:
                raise Exception(f"不支持的合并模式: {merge_mode}")

            # 移除来源文件列(可选)
            if '_source_file' in merged_df.columns:
                source_info = merged_df.pop('_source_file').tolist()

            # 保存
            merged_df.to_excel(output_path, index=False, engine='openpyxl')

            # 设置结果
            result.status = ProcessingStatus.COMPLETED if not errors else ProcessingStatus.PARTIAL
            result.success_count = len(dataframes)
            result.error_count = len(errors)
            result.total_count = len(input_files)
            result.errors = errors
            result.metadata['merged_rows'] = len(merged_df)
            result.metadata['merged_columns'] = len(merged_df.columns)

            logger.info(f"合并完成: 输出行数={len(merged_df)}, 输出列数={len(merged_df.columns)}")

        except Exception as e:
            result.status = ProcessingStatus.FAILED
            result.errors.append(f"合并失败: {str(e)}")
            logger.exception("合并Excel文件失败")

        return result

    def convert_excel_to_word(self,
                            input_path: str,
                            output_path: str,
                            preserve_format: bool = False) -> ProcessingResult:
        """
        Excel转Word(优化版)

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            preserve_format: 是否保留格式(使用openpyxl而非pandas)

        Returns:
            ProcessingResult: 处理结果
        """
        logger.info(f"开始Excel转Word: {input_path}, 保留格式={preserve_format}")

        result = ProcessingResult(status=ProcessingStatus.PENDING)

        try:
            if preserve_format:
                # 使用openpyxl保留格式(性能较低但准确)
                wb = openpyxl.load_workbook(input_path)

                doc = Document()

                for sheet_name in wb.sheetnames:
                    ws = wb[sheet_name]
                    doc.add_heading(sheet_name, level=1)

                    # 转换为表格
                    table_data = []
                    for row in ws.iter_rows(values_only=True):
                        table_data.append([str(cell) if cell is not None else "" for cell in row])

                    if not table_data:
                        doc.add_paragraph("(工作表为空)")
                        continue

                    # 创建Word表格
                    table = doc.add_table(rows=len(table_data), cols=len(table_data[0]))
                    table.style = 'Table Grid'

                    for i, row_data in enumerate(table_data):
                        for j, cell_value in enumerate(row_data):
                            table.cell(i, j).text = cell_value

                    doc.add_page_break()

                doc.save(output_path)

                result.success_count = len(wb.sheetnames)
                result.metadata['sheets'] = wb.sheetnames

            else:
                # 使用pandas快速转换(性能高但格式保留较少)
                sheet_dict = pd.read_excel(input_path, sheet_name=None, dtype=str, engine='openpyxl')

                doc = Document()

                for sheet_name, df in sheet_dict.items():
                    doc.add_heading(sheet_name, level=1)

                    if df.empty:
                        doc.add_paragraph("(该工作表为空)")
                        continue

                    # 填充空值
                    df = df.fillna("")

                    # 创建表格
                    table = doc.add_table(rows=df.shape[0] + 1, cols=df.shape[1])
                    table.style = 'Table Grid'

                    # 标题行
                    for j, column in enumerate(df.columns):
                        table.cell(0, j).text = str(column)
                        for paragraph in table.cell(0, j).paragraphs:
                            for run in paragraph.runs:
                                run.font.bold = True

                    # 数据行
                    for i, (_, row) in enumerate(df.iterrows()):
                        for j, value in enumerate(row):
                            table.cell(i + 1, j).text = str(value) if value is not None else ""

                    if sheet_name != list(sheet_dict.keys())[-1]:
                        doc.add_page_break()

                doc.save(output_path)

                result.success_count = len(sheet_dict)
                result.metadata['sheets'] = list(sheet_dict.keys())

            result.status = ProcessingStatus.COMPLETED
            result.total_count = result.success_count

            logger.info(f"Excel转Word完成: {output_path}")

        except Exception as e:
            result.status = ProcessingStatus.FAILED
            result.errors.append(f"转换失败: {str(e)}")
            logger.exception("Excel转Word失败")

        return result

    def generate_from_template(self,
                              template_path: str,
                              output_path: str,
                              data: Dict[str, Any],
                              placeholder_format: str = '{{{key}}}') -> ProcessingResult:
        """
        根据模板和数据生成Excel文档

        Args:
            template_path: 模板文件路径
            output_path: 输出文件路径
            data: 替换数据字典
            placeholder_format: 占位符格式 (默认 {{{key}}})

        Returns:
            ProcessingResult: 处理结果
        """
        logger.info(f"开始从模板生成文档: {template_path}")
        logger.info(f"数据键: {list(data.keys())}")

        result = ProcessingResult(status=ProcessingStatus.PENDING)
        replaced_count = 0

        try:
            # 加载模板
            wb = openpyxl.load_workbook(template_path)
            logger.info(f"成功加载模板, 包含 {len(wb.sheetnames)} 个工作表")

            # 遍历所有工作表和单元格
            for sheet_name in wb.sheetnames:
                ws = wb[sheet_name]
                logger.info(f"处理工作表: {sheet_name}")

                for row in ws.iter_rows():
                    for cell in row:
                        if cell.value and isinstance(cell.value, str):
                            original_value = cell.value
                            new_value = original_value

                            # 替换占位符
                            for key, value in data.items():
                                placeholder = placeholder_format.replace('key', key)
                                if placeholder in new_value:
                                    new_value = new_value.replace(placeholder, str(value))
                                    replaced_count += 1
                                    logger.debug(f"替换: {placeholder} -> {value}")

                            if new_value != original_value:
                                cell.value = new_value

            # 保存输出
            wb.save(output_path)

            result.status = ProcessingStatus.COMPLETED
            result.success_count = replaced_count
            result.total_count = replaced_count
            result.metadata['sheets'] = wb.sheetnames
            result.metadata['data_keys'] = list(data.keys())

            logger.info(f"模板生成完成: {output_path}, 替换次数={replaced_count}")

        except Exception as e:
            result.status = ProcessingStatus.FAILED
            result.errors.append(f"生成失败: {str(e)}")
            logger.exception("模板生成失败")

        return result

    def batch_generate_from_template(self,
                                     template_path: str,
                                     output_dir: str,
                                     data_list: List[Dict[str, Any]],
                                     placeholder_format: str = '{{{key}}}') -> Dict[str, ProcessingResult]:
        """
        批量生成多个Excel文档

        Args:
            template_path: 模板文件路径
            output_dir: 输出目录
            data_list: 数据列表 (每个字典生成一个文档)
            placeholder_format: 占位符格式

        Returns:
            Dict[str, ProcessingResult]: 各文件的处理结果
        """
        logger.info(f"开始批量生成文档: {len(data_list)}个文档")

        results = {}

        for i, data in enumerate(data_list):
            file_name = f"document_{i+1}.xlsx"
            output_path = os.path.join(output_dir, file_name)

            logger.info(f"生成文档 {i+1}/{len(data_list)}: {file_name}")

            result = self.generate_from_template(
                template_path=template_path,
                output_path=output_path,
                data=data,
                placeholder_format=placeholder_format
            )

            results[file_name] = result

            if result.status == ProcessingStatus.FAILED:
                logger.error(f"文档生成失败: {file_name}")

        # 汇总结果
        success_count = sum(1 for r in results.values() if r.status == ProcessingStatus.COMPLETED)
        logger.info(f"批量生成完成: {success_count}/{len(data_list)} 个成功")

        return results


# 单例实例
_service_instance = None

def get_business_service(processor: Optional[ExcelProcessor] = None) -> BusinessService:
    """
    获取业务服务实例(单例模式)

    Args:
        processor: Excel处理器实例

    Returns:
        BusinessService: 业务服务实例
    """
    global _service_instance

    if _service_instance is None:
        _service_instance = BusinessService(processor=processor)

    return _service_instance
