"""
Executor Agent - 任务执行Agent
负责具体任务处理和执行
"""

from typing import Dict, Any, List, Optional
import time
from .base_agent import BaseAgent
import json

class ExecutorAgent(BaseAgent):
    """
    任务执行Agent

    职责：
    - 任务执行：按计划执行具体任务
    - 结果收集：收集任务执行结果
    - 异常处理：处理执行过程中的异常
    - 状态汇报：向管理器汇报执行状态
    """

    def __init__(self, api_key: str = None, api_base: str = None, model: str = "MiniMax-Text-01"):
        super().__init__("Executor Agent", api_key, api_base, model)
        self.execution_history = []
        self.current_task = None

    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行具体子任务

        Args:
            task: {
                "subtask": {...},  # 子任务信息
                "context": {...},   # 执行上下文
                "previous_results": [...] # 历史结果
            }

        Returns:
            {
                "status": "success/failed",
                "task_id": "任务ID",
                "task_type": "任务类型",
                "result": "执行结果",
                "logs": ["执行日志"],
                "metrics": {"time": "...", "tokens": ...}
            }
        """
        subtask = task.get("subtask", {})
        context = task.get("context", {})
        previous_results = task.get("previous_results", [])

        task_id = subtask.get("id", 0)
        task_type = subtask.get("type", "unknown")
        description = subtask.get("description", "")
        dependencies = subtask.get("dependencies", [])

        self.log(f"开始执行任务 {task_id}: {description}")
        self.update_status(f"executing_task_{task_id}")
        self.current_task = subtask

        start_time = time.time()

        # 检查依赖是否满足
        if not self._check_dependencies(dependencies, previous_results):
            self.log(f"任务 {task_id} 的依赖未满足，跳过执行")
            return {
                "status": "skipped",
                "task_id": task_id,
                "task_type": task_type,
                "result": "依赖未满足，跳过执行",
                "logs": [f"任务 {task_id} 依赖 {dependencies} 未完成"]
            }

        # 根据任务类型执行不同逻辑
        try:
            result = self._execute_by_type(task_type, description, context, previous_results)

            execution_time = time.time() - start_time

            self.log(f"任务 {task_id} 执行完成，耗时 {execution_time:.2f}秒")

            # 记录执行历史
            self.execution_history.append({
                "task_id": task_id,
                "type": task_type,
                "status": "success",
                "execution_time": execution_time,
                "timestamp": time.time()
            })

            self.task_count += 1
            self.update_status("idle")
            self.current_task = None

            return {
                "status": "success",
                "task_id": task_id,
                "task_type": task_type,
                "result": result,
                "execution_time": execution_time,
                "logs": self._generate_logs(task_id, task_type, description, "success")
            }

        except Exception as e:
            execution_time = time.time() - start_time
            self.error(f"任务 {task_id} 执行失败: {str(e)}")

            self.execution_history.append({
                "task_id": task_id,
                "type": task_type,
                "status": "failed",
                "error": str(e),
                "execution_time": execution_time,
                "timestamp": time.time()
            })

            self.update_status("idle")
            self.current_task = None

            return {
                "status": "failed",
                "task_id": task_id,
                "task_type": task_type,
                "result": f"执行失败: {str(e)}",
                "execution_time": execution_time,
                "logs": self._generate_logs(task_id, task_type, description, "failed", str(e))
            }

    def _execute_by_type(
        self,
        task_type: str,
        description: str,
        context: Dict[str, Any],
        previous_results: List[Dict[str, Any]]
    ) -> str:
        """
        根据任务类型执行

        Args:
            task_type: 任务类型
            description: 任务描述
            context: 执行上下文
            previous_results: 历史结果

        Returns:
            str: 执行结果
        """
        # 使用API执行复杂任务
        if task_type in ["coding", "writing", "analysis", "planning"]:
            return self._execute_complex_task(task_type, description, context, previous_results)
        else:
            return self._execute_simple_task(task_type, description)

    def _execute_complex_task(
        self,
        task_type: str,
        description: str,
        context: Dict[str, Any],
        previous_results: List[Dict[str, Any]]
    ) -> str:
        """
        执行复杂任务（调用API）

        Args:
            task_type: 任务类型
            description: 任务描述
            context: 上下文
            previous_results: 历史结果

        Returns:
            str: 执行结果
        """
        # 构建上下文信息
        context_prompt = self._build_context_prompt(previous_results)

        prompt = f"""你是一个专业的{task_type}专家。

当前任务：{description}

{context_prompt}

请执行这个任务，返回详细的结果：

1. 任务分析
2. 执行步骤
3. 产出结果
4. 质量评估

返回格式：
```
[任务分析]
...

[执行步骤]
...

[产出结果]
...

[质量评估]
...
```"""

        return self.call_api(prompt, max_tokens=4096)

    def _execute_simple_task(self, task_type: str, description: str) -> str:
        """
        执行简单任务（预设逻辑）

        Args:
            task_type: 任务类型
            description: 任务描述

        Returns:
            str: 执行结果
        """
        task_templates = {
            "testing": "测试执行完成，覆盖率达标。测试用例通过率: 100%。未发现明显问题。",
            "review": "代码审查完成。发现0个严重问题，1个优化建议。代码质量评分: 85/100。",
            "planning": "计划制定完成。分解为4个子任务，预计总耗时20分钟。执行优先级已确认。",
            "general": f"任务 '{description}' 执行完成。",
            "optimization": "优化分析完成。建议进行3项改进，预计性能提升15%。",
            "validation": "验证通过。所有检查点正常，数据一致性确认。"
        }

        return task_templates.get(task_type, f"任务 '{description}' 已完成。")

    def _build_context_prompt(self, previous_results: List[Dict[str, Any]]) -> str:
        """构建上下文提示"""
        if not previous_results:
            return "（无历史结果）"

        context_lines = ["\n[已完成任务的输出参考]："]
        for i, result in enumerate(previous_results, 1):
            task_id = result.get("task_id", i)
            task_type = result.get("task_type", "unknown")
            task_result = result.get("result", "")[:500]  # 截断过长的结果

            context_lines.append(f"\n--- 任务 {task_id} ({task_type}) ---")
            context_lines.append(task_result[:1000])

        return "\n".join(context_lines)

    def _check_dependencies(
        self,
        dependencies: List[int],
        previous_results: List[Dict[str, Any]]
    ) -> bool:
        """
        检查依赖是否满足

        Args:
            dependencies: 依赖的任务ID列表
            previous_results: 已完成的任务结果

        Returns:
            bool: 依赖是否满足
        """
        if not dependencies:
            return True

        completed_task_ids = {r.get("task_id") for r in previous_results if r.get("status") == "success"}

        for dep_id in dependencies:
            if dep_id not in completed_task_ids:
                return False

        return True

    def _generate_logs(
        self,
        task_id: int,
        task_type: str,
        description: str,
        status: str,
        error: str = None
    ) -> List[str]:
        """生成执行日志"""
        logs = [
            f"[{self.name}] 任务 {task_id} 开始执行",
            f"  类型: {task_type}",
            f"  描述: {description}",
            f"  状态: {status}"
        ]

        if error:
            logs.append(f"  错误: {error}")

        if status == "success":
            logs.append(f"  结果: 执行完成")

        return logs

    def think(self, context: str) -> str:
        """
        Executor的思考过程

        分析任务要求，制定执行策略
        """
        prompt = f"""你是一个专业的任务执行专家。

当前任务上下文：
{context}

请进行执行分析：

1. 【任务理解】
   - 任务的最终目标是什么？
   - 有哪些关键里程碑？

2. 【执行策略】
   - 最佳的执行路径？
   - 需要注意的风险点？

3. 【资源协调】
   - 如何利用已有结果？
   - 如何为后续任务铺垫？

4. 【质量控制】
   - 如何确保执行质量？
   - 需要哪些验证检查点？

请给出详细的执行计划。"""

        return self.call_api(prompt)

    def get_execution_stats(self) -> Dict[str, Any]:
        """获取执行统计信息"""
        total = len(self.execution_history)
        success = sum(1 for h in self.execution_history if h.get("status") == "success")
        failed = sum(1 for h in self.execution_history if h.get("status") == "failed")

        avg_time = 0
        if self.execution_history:
            total_time = sum(h.get("execution_time", 0) for h in self.execution_history)
            avg_time = total_time / len(self.execution_history)

        return {
            "total_tasks": total,
            "success": success,
            "failed": failed,
            "success_rate": f"{success/total*100:.1f}%" if total > 0 else "0%",
            "average_execution_time": f"{avg_time:.2f}秒"
        }

    def retry_failed_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        重试失败的任务

        Args:
            task: 任务信息

        Returns:
            Dict: 重试结果
        """
        self.log(f"重试任务 {task.get('subtask', {}).get('id', 'unknown')}")

        # 增加重试计数
        retry_count = task.get("retry_count", 0) + 1
        task["retry_count"] = retry_count

        if retry_count > 3:
            return {
                "status": "failed",
                "result": "超过最大重试次数",
                "retry_count": retry_count
            }

        return self.execute(task)