"""
日志工具
统一的日志记录管理
"""

import logging
import sys
from datetime import datetime
from typing import Optional

class Logger:
    """
    统一日志管理器

    支持：
    - 控制台输出
    - 文件输出
    - 日志级别控制
    - 格式化输出
    """

    _instances = {}

    def __new__(cls, name: str = "MultiAgent"):
        if name not in cls._instances:
            instance = super().__new__(cls)
            instance._init_logger(name)
            cls._instances[name] = instance
        return cls._instances[name]

    def _init_logger(self, name: str):
        """初始化日志器"""
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        self.logger.propagate = False

        # 清除已有的handlers
        if self.logger.handlers:
            self.logger.handlers.clear()

        # 控制台处理器
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)

        # 格式化
        formatter = logging.Formatter(
            '[%(asctime)s] [%(name)s] - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(formatter)

        self.logger.addHandler(console_handler)

    def set_level(self, level: str):
        """
        设置日志级别

        Args:
            level: DEBUG/INFO/WARNING/ERROR
        """
        level_map = {
            "DEBUG": logging.DEBUG,
            "INFO": logging.INFO,
            "WARNING": logging.WARNING,
            "ERROR": logging.ERROR
        }
        self.logger.setLevel(level_map.get(level.upper(), logging.INFO))

    def info(self, msg: str):
        """打印信息日志"""
        self.logger.info(msg)

    def error(self, msg: str):
        """打印错误日志"""
        self.logger.error(msg)

    def debug(self, msg: str):
        """打印调试日志"""
        self.logger.debug(msg)

    def warning(self, msg: str):
        """打印警告日志"""
        self.logger.warning(msg)

    def critical(self, msg: str):
        """打印严重错误日志"""
        self.logger.critical(msg)

    def exception(self, msg: str):
        """打印异常日志（包含堆栈信息）"""
        self.logger.exception(msg)

def get_logger(name: str = "MultiAgent") -> Logger:
    """获取Logger实例"""
    return Logger(name)