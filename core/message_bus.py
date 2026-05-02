"""
消息总线 - Agent间消息传递机制
支持发布-订阅模式，实现Agent间的松耦合通信
"""

from typing import Dict, Any, List, Callable
from collections import defaultdict
import time

class MessageBus:
    """
    消息总线

    提供Agent间的消息传递机制
    支持：
    - 发布-订阅模式
    - 消息持久化
    - 事件监听
    """

    def __init__(self):
        self.subscribers: Dict[str, List[Callable]] = defaultdict(list)
        self.message_history: List[Dict[str, Any]] = []
        self.queue: List[Dict[str, Any]] = []
        self.max_history = 1000

    def subscribe(self, event_type: str, callback: Callable):
        """
        订阅消息

        Args:
            event_type: 事件类型
            callback: 回调函数
        """
        self.subscribers[event_type].append(callback)

    def unsubscribe(self, event_type: str, callback: Callable):
        """
        取消订阅

        Args:
            event_type: 事件类型
            callback: 回调函数
        """
        if event_type in self.subscribers:
            self.subscribers[event_type].remove(callback)

    def publish(self, event_type: str, data: Dict[str, Any]):
        """
        发布消息

        Args:
            event_type: 事件类型
            data: 消息数据
        """
        message = {
            "type": event_type,
            "data": data,
            "timestamp": time.time()
        }

        # 加入队列
        self.queue.append(message)

        # 加入历史
        self.message_history.append(message)
        if len(self.message_history) > self.max_history:
            self.message_history.pop(0)

        # 通知订阅者
        if event_type in self.subscribers:
            for callback in self.subscribers[event_type]:
                try:
                    callback(message)
                except Exception as e:
                    print(f"消息处理错误: {e}")

    def get_messages(self, event_type: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """
        获取消息历史

        Args:
            event_type: 事件类型过滤（可选）
            limit: 返回数量限制

        Returns:
            List: 消息列表
        """
        if event_type:
            messages = [m for m in self.message_history if m.get("type") == event_type]
        else:
            messages = self.message_history

        return messages[-limit:]

    def get_queue_size(self) -> int:
        """获取队列大小"""
        return len(self.queue)

    def clear(self):
        """清空消息队列"""
        self.queue.clear()
        self.message_history.clear()