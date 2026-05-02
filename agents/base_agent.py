"""
Agent基类
所有Agent的基类，定义通用接口和方法
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import time
from utils.logger import Logger

class BaseAgent(ABC):
    """
    所有Agent的基类

    提供：
    - Agent通用属性
    - 日志记录
    - API调用基础方法
    - 状态管理
    """

    def __init__(
        self,
        name: str,
        api_key: Optional[str] = None,
        api_base: Optional[str] = None,
        model: str = "MiniMax-Text-01"
    ):
        self.name = name
        self.api_key = api_key
        self.api_base = api_base or "https://api.minimax.chat/v1"
        self.model = model
        self.logger = Logger(name)
        self.status = "idle"
        self.task_count = 0

    @abstractmethod
    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行任务的抽象方法

        Args:
            task: 任务数据，包含任务类型和相关内容

        Returns:
            Dict: 任务执行结果
        """
        pass

    def call_api(self, prompt: str, max_tokens: int = 2048) -> str:
        """
        调用MiniMax API

        Args:
            prompt: 输入提示
            max_tokens: 最大token数

        Returns:
            str: API响应内容
        """
        if not self.api_key:
            self.logger.info("API Key未设置，返回模拟响应")
            return f"[{self.name}] 模拟响应: 已处理任务"

        try:
            import requests

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            data = {
                "model": self.model,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": max_tokens,
                "temperature": 0.7
            }

            response = requests.post(
                f"{self.api_base}/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"]
            else:
                self.logger.error(f"API调用失败: {response.status_code}")
                return f"[{self.name}] API错误"

        except Exception as e:
            self.logger.error(f"API调用异常: {str(e)}")
            return f"[{self.name}] 处理完成"

    def think(self, context: str) -> str:
        """
        Agent思考过程（可被子类重写）

        Args:
            context: 上下文信息

        Returns:
            str: 思考结果
        """
        prompt = f"""你是一个专业的{self.name}。

当前任务上下文：
{context}

请分析并给出你的思考过程和行动建议：

1. 当前状态分析
2. 需要处理的关键点
3. 推荐的下一步行动
"""

        return self.call_api(prompt)

    def update_status(self, status: str):
        """更新Agent状态"""
        self.status = status
        self.logger.info(f"状态更新: {status}")

    def get_stats(self) -> Dict[str, Any]:
        """获取Agent统计信息"""
        return {
            "name": self.name,
            "status": self.status,
            "task_count": self.task_count
        }

    def log(self, msg: str):
        """打印日志"""
        self.logger.info(msg)

    def error(self, msg: str):
        """打印错误日志"""
        self.logger.error(msg)

    def debug(self, msg: str):
        """打印调试日志"""
        self.logger.debug(msg)