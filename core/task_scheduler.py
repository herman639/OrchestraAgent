"""
任务调度器 - 负责任务队列管理和调度
支持任务优先级、依赖关系、并行/串行执行
"""

from typing import Dict, Any, List, Optional
from collections import deque
import time

class TaskScheduler:
    """
    任务调度器

    负责：
    - 任务队列管理
    - 任务优先级排序
    - 依赖关系处理
    - 执行状态跟踪
    """

    def __init__(self):
        self.task_queue: deque = deque()
        self.completed_tasks: Dict[int, Dict[str, Any]] = {}
        self.running_tasks: Dict[int, Dict[str, Any]] = {}
        self.failed_tasks: Dict[int, Dict[str, Any]] = {}

    def add_task(self, task: Dict[str, Any]):
        """
        添加任务到队列

        Args:
            task: 任务信息，包含 id, priority, dependencies 等
        """
        task_id = task.get("id")
        priority = task.get("priority", 5)

        # 创建任务项
        task_item = {
            "id": task_id,
            "task": task,
            "priority": priority,
            "added_time": time.time(),
            "status": "pending"
        }

        # 按优先级插入
        inserted = False
        for i, q_task in enumerate(self.task_queue):
            if priority < q_task.get("priority", 5):
                self.task_queue.insert(i, task_item)
                inserted = True
                break

        if not inserted:
            self.task_queue.append(task_item)

    def get_next_task(self) -> Optional[Dict[str, Any]]:
        """
        获取下一个可执行的任务

        Returns:
            Optional[Dict]: 任务信息，如果没有可用任务返回None
        """
        while self.task_queue:
            task_item = self.task_queue.popleft()
            task = task_item.get("task", {})
            task_id = task.get("id")

            # 检查依赖是否满足
            dependencies = task.get("dependencies", [])
            if self._check_dependencies(dependencies):
                task_item["status"] = "running"
                task_item["start_time"] = time.time()
                self.running_tasks[task_id] = task_item
                return task

            # 依赖未满足，放回队列
            else:
                # 放回队列末尾
                task_item["status"] = "waiting"
                self.task_queue.append(task_item)

        return None

    def _check_dependencies(self, dependencies: List[int]) -> bool:
        """
        检查依赖是否满足

        Args:
            dependencies: 依赖的任务ID列表

        Returns:
            bool: 依赖是否都完成了
        """
        for dep_id in dependencies:
            if dep_id not in self.completed_tasks:
                return False
        return True

    def mark_completed(self, task_id: int, result: Dict[str, Any] = None):
        """
        标记任务为完成

        Args:
            task_id: 任务ID
            result: 任务执行结果
        """
        if task_id in self.running_tasks:
            task_item = self.running_tasks.pop(task_id)
            task_item["status"] = "completed"
            task_item["result"] = result
            task_item["end_time"] = time.time()
            task_item["duration"] = task_item["end_time"] - task_item.get("start_time", 0)
            self.completed_tasks[task_id] = task_item

    def mark_failed(self, task_id: int, error: str):
        """
        标记任务为失败

        Args:
            task_id: 任务ID
            error: 错误信息
        """
        if task_id in self.running_tasks:
            task_item = self.running_tasks.pop(task_id)
            task_item["status"] = "failed"
            task_item["error"] = error
            task_item["end_time"] = time.time()
            task_item["duration"] = task_item["end_time"] - task_item.get("start_time", 0)
            self.failed_tasks[task_id] = task_item

    def get_queue_size(self) -> int:
        """获取队列中的任务数量"""
        return len(self.task_queue)

    def get_status(self) -> Dict[str, Any]:
        """
        获取调度器状态

        Returns:
            Dict: 状态信息
        """
        return {
            "pending": len(self.task_queue),
            "running": len(self.running_tasks),
            "completed": len(self.completed_tasks),
            "failed": len(self.failed_tasks)
        }

    def clear(self):
        """清空调度器"""
        self.task_queue.clear()
        self.completed_tasks.clear()
        self.running_tasks.clear()
        self.failed_tasks.clear()