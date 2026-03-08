"""
临时文件管理工具

提供临时文件和目录的上下文管理器,确保资源被正确清理
"""

import os
import tempfile
import shutil
import logging
from contextlib import contextmanager
from typing import Optional

logger = logging.getLogger(__name__)


@contextmanager
def temp_file(suffix: str = '', prefix: str = 'temp_', delete: bool = True):
    """
    临时文件上下文管理器,确保资源被清理
    
    Args:
        suffix: 文件后缀 (例如 '.xlsx', '.docx')
        prefix: 文件名前缀
        delete: 是否在退出时删除文件
    
    Yields:
        str: 临时文件路径
    
    Example:
        >>> with temp_file(suffix='.xlsx') as input_path:
        ...     # 写入数据到input_path
        ...     with open(input_path, 'wb') as f:
        ...         f.write(data)
        ...     # 处理文件
        ... # 文件自动被删除
    """
    fd, path = tempfile.mkstemp(suffix=suffix, prefix=prefix)
    os.close(fd)
    
    try:
        logger.debug(f"创建临时文件: {path}")
        yield path
    finally:
        if delete and os.path.exists(path):
            try:
                os.unlink(path)
                logger.debug(f"已清理临时文件: {path}")
            except Exception as e:
                logger.warning(f"清理临时文件失败 {path}: {e}")


@contextmanager
def temp_dir(suffix: str = '', prefix: str = 'temp_'):
    """
    临时目录上下文管理器,确保资源被清理
    
    Args:
        suffix: 目录名后缀
        prefix: 目录名前缀
    
    Yields:
        str: 临时目录路径
    
    Example:
        >>> with temp_dir() as temp_dir_path:
        ...     # 在临时目录中操作
        ...     output_path = os.path.join(temp_dir_path, 'output.xlsx')
        ...     # 处理文件
        ... # 目录自动被删除
    """
    path = tempfile.mkdtemp(suffix=suffix, prefix=prefix)
    
    try:
        logger.debug(f"创建临时目录: {path}")
        yield path
    finally:
        if os.path.exists(path):
            try:
                shutil.rmtree(path)
                logger.debug(f"已清理临时目录: {path}")
            except Exception as e:
                logger.warning(f"清理临时目录失败 {path}: {e}")


class TempFileManager:
    """
    临时文件管理器类
    
    用于管理多个临时文件的创建和清理
    """
    
    def __init__(self):
        self.files = []
        self.dirs = []
    
    def create_temp_file(self, suffix: str = '', prefix: str = 'temp_') -> str:
        """
        创建临时文件并记录
        
        Args:
            suffix: 文件后缀
            prefix: 文件名前缀
        
        Returns:
            str: 临时文件路径
        """
        fd, path = tempfile.mkstemp(suffix=suffix, prefix=prefix)
        os.close(fd)
        self.files.append(path)
        logger.debug(f"创建临时文件: {path}")
        return path
    
    def create_temp_dir(self, suffix: str = '', prefix: str = 'temp_') -> str:
        """
        创建临时目录并记录
        
        Args:
            suffix: 目录名后缀
            prefix: 目录名前缀
        
        Returns:
            str: 临时目录路径
        """
        path = tempfile.mkdtemp(suffix=suffix, prefix=prefix)
        self.dirs.append(path)
        logger.debug(f"创建临时目录: {path}")
        return path
    
    def cleanup(self):
        """清理所有管理的临时文件和目录"""
        # 清理文件
        for file_path in self.files:
            if os.path.exists(file_path):
                try:
                    os.unlink(file_path)
                    logger.debug(f"已清理临时文件: {file_path}")
                except Exception as e:
                    logger.warning(f"清理临时文件失败 {file_path}: {e}")
        
        # 清理目录
        for dir_path in self.dirs:
            if os.path.exists(dir_path):
                try:
                    shutil.rmtree(dir_path)
                    logger.debug(f"已清理临时目录: {dir_path}")
                except Exception as e:
                    logger.warning(f"清理临时目录失败 {dir_path}: {e}")
        
        # 清空列表
        self.files.clear()
        self.dirs.clear()
    
    def __enter__(self):
        """支持上下文管理器协议"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出时自动清理"""
        self.cleanup()
        return False


# 便捷函数
def create_temp_file(suffix: str = '', prefix: str = 'temp_') -> str:
    """
    创建临时文件(需要手动清理)
    
    Args:
        suffix: 文件后缀
        prefix: 文件名前缀
    
    Returns:
        str: 临时文件路径
    """
    fd, path = tempfile.mkstemp(suffix=suffix, prefix=prefix)
    os.close(fd)
    logger.debug(f"创建临时文件: {path}")
    return path


def create_temp_dir(suffix: str = '', prefix: str = 'temp_') -> str:
    """
    创建临时目录(需要手动清理)
    
    Args:
        suffix: 目录名后缀
        prefix: 目录名前缀
    
    Returns:
        str: 临时目录路径
    """
    path = tempfile.mkdtemp(suffix=suffix, prefix=prefix)
    logger.debug(f"创建临时目录: {path}")
    return path


def cleanup_temp_file(path: str) -> bool:
    """
    清理单个临时文件
    
    Args:
        path: 文件路径
    
    Returns:
        bool: 是否成功清理
    """
    if os.path.exists(path):
        try:
            os.unlink(path)
            logger.debug(f"已清理临时文件: {path}")
            return True
        except Exception as e:
            logger.warning(f"清理临时文件失败 {path}: {e}")
            return False
    return False


def cleanup_temp_dir(path: str) -> bool:
    """
    清理单个临时目录
    
    Args:
        path: 目录路径
    
    Returns:
        bool: 是否成功清理
    """
    if os.path.exists(path):
        try:
            shutil.rmtree(path)
            logger.debug(f"已清理临时目录: {path}")
            return True
        except Exception as e:
            logger.warning(f"清理临时目录失败 {path}: {e}")
            return False
    return False


if __name__ == '__main__':
    # 测试代码
    print("测试临时文件管理器...")
    
    # 测试上下文管理器
    with temp_file(suffix='.txt') as f:
        print(f"创建临时文件: {f}")
        with open(f, 'w') as tf:
            tf.write("测试内容")
        with open(f, 'r') as tf:
            print(f"文件内容: {tf.read()}")
        print("文件将在退出时自动删除")
    
    print("\n测试临时目录管理器...")
    with temp_dir() as d:
        print(f"创建临时目录: {d}")
        test_file = os.path.join(d, 'test.txt')
        with open(test_file, 'w') as tf:
            tf.write("测试文件")
        print(f"创建测试文件: {test_file}")
        print("目录将在退出时自动删除")
    
    print("\n测试TempFileManager类...")
    with TempFileManager() as manager:
        file1 = manager.create_temp_file(suffix='.txt')
        file2 = manager.create_temp_file(suffix='.log')
        dir1 = manager.create_temp_dir()
        
        print(f"创建文件: {file1}, {file2}")
        print(f"创建目录: {dir1}")
        print("退出时将自动清理所有资源")
    
    print("\n所有测试完成!")
