"""
配置文件
统一管理系统配置
"""

import os
from typing import Optional

class Config:
    """
    配置管理类

    管理所有配置项
    """

    # API配置
    API_KEY: Optional[str] = os.getenv("MINIMAX_API_KEY", "")
    API_BASE: str = os.getenv("MINIMAX_API_BASE", "https://api.minimax.chat/v1")

    # 模型配置
    MODEL: str = "MiniMax-Text-01"
    MAX_TOKENS: int = 4096
    TEMPERATURE: float = 0.7
    TOP_P: float = 0.95

    # Agent配置
    AGENTS = {
        "planner": {
            "name": "Planner Agent",
            "max_retries": 3,
            "timeout": 60
        },
        "executor": {
            "name": "Executor Agent",
            "max_retries": 3,
            "timeout": 120
        },
        "reporter": {
            "name": "Reporter Agent",
            "max_retries": 3,
            "timeout": 60
        }
    }

    # 任务配置
    TASK = {
        "max_chain_length": 5,
        "task_timeout": 300,
        "enable_parallel": True,
        "max_parallel_tasks": 5
    }

    # 日志配置
    LOG = {
        "level": "INFO",
        "format": "[%(asctime)s] [%(name)s] - %(levelname)s - %(message)s",
        "file": "agent.log"
    }

    @classmethod
    def update(cls, key: str, value):
        """
        更新配置

        Args:
            key: 配置键（支持点号分隔，如 'API.KEY'）
            value: 配置值
        """
        keys = key.split(".")
        obj = cls

        for k in keys[:-1]:
            obj = getattr(obj, k)

        setattr(obj, keys[-1], value)

    @classmethod
    def get(cls, key: str, default=None):
        """
        获取配置

        Args:
            key: 配置键（支持点号分隔）
            default: 默认值

        Returns:
            配置值
        """
        keys = key.split(".")
        obj = cls

        try:
            for k in keys:
                obj = getattr(obj, k)
            return obj
        except AttributeError:
            return default

    @classmethod
    def load_env(cls):
        """从环境变量加载配置"""
        cls.API_KEY = os.getenv("MINIMAX_API_KEY", cls.API_KEY)
        cls.API_BASE = os.getenv("MINIMAX_API_BASE", cls.API_BASE)