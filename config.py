# 配置文件
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# MiniMax API 配置
MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY", "")
MINIMAX_API_BASE = os.getenv("MINIMAX_API_BASE", "https://api.minimax.chat/v1")

# 模型配置
MODEL_CONFIG = {
    "model": "MiniMax-Text-01",
    "max_tokens": 4096,
    "temperature": 0.7,
    "top_p": 0.95
}

# Agent配置
AGENT_CONFIG = {
    "planner": {
        "name": "Planner Agent",
        "description": "任务策划Agent，负责分析需求和分解任务",
        "max_retries": 3
    },
    "executor": {
        "name": "Executor Agent",
        "description": "任务执行Agent，负责具体任务处理",
        "max_retries": 3
    },
    "reporter": {
        "name": "Reporter Agent",
        "description": "结果汇总Agent，负责整合结果生成报告",
        "max_retries": 3
    }
}

# 任务配置
TASK_CONFIG = {
    "max_chain_length": 5,
    "task_timeout": 300,
    "enable_parallel": True
}

# 日志配置
LOG_CONFIG = {
    "level": "INFO",
    "format": "[%(asctime)s] [%(name)s] - %(levelname)s - %(message)s",
    "file": "agent.log"
}