"""
Agent管理器 - 协调多Agent协作
核心组件：协调整个多Agent系统的工作流程
"""

from typing import Dict, Any, Optional, List
import time
from agents import PlannerAgent, ExecutorAgent, ReporterAgent
from .message_bus import MessageBus
from .task_scheduler import TaskScheduler
from utils.logger import Logger

class AgentManager:
    """
    多Agent协调器

    负责任务分配、结果收集和流程控制

    工作流程：
    1. 用户输入 → Planner 任务规划
    2. Planner → Executor 任务执行
    3. Executor → Reporter 结果汇总
    4. Reporter → 最终报告
    """

    def __init__(self, api_key: str = None, api_base: str = None, model: str = "MiniMax-Text-01"):
        """
        初始化Agent管理器

        Args:
            api_key: MiniMax API密钥
            api_base: API地址
            model: 模型名称
        """
        self.api_key = api_key
        self.api_base = api_base
        self.model = model
        self.logger = Logger("AgentManager")

        # 初始化消息总线
        self.message_bus = MessageBus()

        # 初始化任务调度器
        self.task_scheduler = TaskScheduler()

        # 初始化所有Agent
        self._init_agents()

        # 执行统计
        self.execution_count = 0
        self.total_chain_length = 0

        self.logger.info("AgentManager 初始化完成")
        self.logger.info(f"  - Planner Agent: {self.planner.name}")
        self.logger.info(f"  - Executor Agent: {self.executor.name}")
        self.logger.info(f"  - Reporter Agent: {self.reporter.name}")

    def _init_agents(self):
        """初始化所有Agent"""
        self.planner = PlannerAgent(
            api_key=self.api_key,
            api_base=self.api_base,
            model=self.model
        )
        self.executor = ExecutorAgent(
            api_key=self.api_key,
            api_base=self.api_base,
            model=self.model
        )
        self.reporter = ReporterAgent(
            api_key=self.api_key,
            api_base=self.api_base,
            model=self.model
        )

    def run(self, user_input: str, enable_chain: bool = False) -> Dict[str, Any]:
        """
        执行完整的多Agent协作流程

        Args:
            user_input: 用户输入的需求
            enable_chain: 是否启用长链推理模式

        Returns:
            {
                "status": "success/failed",
                "original_input": "...",
                "planning_result": {...},
                "task_results": [...],
                "final_report": "...",
                "summary": {...},
                "chain_count": 1  # 推理链长度
            }
        """
        self.logger.info("=" * 60)
        self.logger.info("多Agent协作流程启动")
        self.logger.info("=" * 60)

        self.execution_count += 1
        start_time = time.time()

        try:
            # 阶段1: Planner分析需求，分解任务
            self.logger.info("\n[阶段1] Planner Agent - 任务规划")
            self.logger.info("-" * 40)

            planning_result = self.planner.execute({
                "input": user_input,
                "context": {}
            })

            subtasks = planning_result.get("subtasks", [])
            self.logger.info(f"任务分解完成: {len(subtasks)} 个子任务")
            self.logger.info(f"规划策略: {planning_result.get('strategy', 'N/A')}")

            # 阶段2: Executor执行每个子任务
            self.logger.info("\n[阶段2] Executor Agent - 任务执行")
            self.logger.info("-" * 40)

            task_results = []
            previous_results = []

            for i, subtask in enumerate(subtasks, 1):
                self.logger.info(f"  [{i}/{len(subtasks)}] 执行任务 {subtask.get('id')}: {subtask.get('description')}")

                result = self.executor.execute({
                    "subtask": subtask,
                    "context": planning_result,
                    "previous_results": previous_results
                })

                task_results.append(result)
                previous_results.append(result)

                # 记录到消息总线
                self.message_bus.publish(
                    "task_completed",
                    {
                        "task_id": subtask.get("id"),
                        "status": result.get("status"),
                        "executor_feedback": result.get("result", "")[:100]
                    }
                )

            # 统计执行信息
            executor_stats = self.executor.get_execution_stats()
            self.logger.info(f"\n执行统计: {executor_stats.get('success_rate', '0%')} 成功率")

            # 阶段3: Reporter汇总结果
            self.logger.info("\n[阶段3] Reporter Agent - 结果汇总")
            self.logger.info("-" * 40)

            final_result = self.reporter.execute({
                "subtask_results": task_results,
                "original_request": user_input,
                "planning_result": planning_result,
                "execution_stats": executor_stats
            })

            total_time = time.time() - start_time

            # 输出最终报告
            self.logger.info("\n" + "=" * 60)
            self.logger.info("流程执行完成")
            self.logger.info("=" * 60)

            result = {
                "status": "success",
                "original_input": user_input,
                "planning_result": planning_result,
                "task_results": task_results,
                "final_report": final_result.get("report", ""),
                "summary": final_result.get("summary", {}),
                "quality_score": final_result.get("quality_score", 0),
                "recommendations": final_result.get("recommendations", []),
                "chain_count": 1,
                "total_time": f"{total_time:.2f}秒"
            }

            self._log_result_summary(result)

            return result

        except Exception as e:
            self.logger.error(f"执行过程中发生错误: {str(e)}")
            return {
                "status": "failed",
                "original_input": user_input,
                "error": str(e),
                "chain_count": 1
            }

    def run_chain(self, user_input: str, max_chain: int = 5) -> Dict[str, Any]:
        """
        长链推理模式

        适用于复杂任务，需要多轮迭代

        Args:
            user_input: 用户输入
            max_chain: 最大迭代次数

        Returns:
            Dict: 最终结果
        """
        self.logger.info("=" * 60)
        self.logger.info(f"长链推理模式启动 (最大 {max_chain} 轮)")
        self.logger.info("=" * 60)

        current_input = user_input
        chain_count = 0
        all_results = []

        while chain_count < max_chain:
            chain_count += 1
            self.logger.info(f"\n{'='*40}")
            self.logger.info(f"推理链 {chain_count}/{max_chain}")
            self.logger.info(f"{'='*40}")

            # 执行一轮协作
            result = self.run(current_input)

            # 记录结果
            all_results.append({
                "chain": chain_count,
                "result": result
            })

            # 检查是否需要继续推理
            if self._should_continue(result):
                current_input = self._generate_next_input(result)
                self.logger.info(f"\n任务未完成，继续下一轮推理...")
                self.logger.info(f"下一轮输入: {current_input[:50]}...")
            else:
                self.logger.info("\n任务完成，终止推理链")
                break

        # 汇总所有推理链的结果
        final_result = self._merge_chain_results(all_results, chain_count)

        self.total_chain_length += chain_count

        return final_result

    def run_parallel(self, tasks: List[str]) -> List[Dict[str, Any]]:
        """
        并行执行多个任务

        Args:
            tasks: 任务列表

        Returns:
            List: 每个任务的结果
        """
        self.logger.info(f"并行执行 {len(tasks)} 个任务")

        results = []
        for i, task in enumerate(tasks, 1):
            self.logger.info(f"\n[{i}/{len(tasks)}] 处理任务: {task[:50]}...")
            result = self.run(task)
            results.append(result)

        return results

    def _should_continue(self, result: Dict[str, Any]) -> bool:
        """
        判断是否需要继续推理

        Args:
            result: 当前执行结果

        Returns:
            bool: 是否继续
        """
        # 检查是否有失败的任务
        summary = result.get("summary", {})
        failed = summary.get("failed", 0)

        if failed > 0:
            self.logger.info(f"检测到 {failed} 个失败任务，准备重试...")
            return True

        # 检查质量评分
        quality_score = result.get("quality_score", 0)
        if quality_score < 70:
            self.logger.info(f"质量评分过低 ({quality_score})，继续优化...")
            return True

        return False

    def _generate_next_input(self, result: Dict[str, Any]) -> str:
        """
        生成下一轮推理的输入

        Args:
            result: 当前执行结果

        Returns:
            str: 下一轮输入
        """
        failed_tasks = [
            r for r in result.get("task_results", [])
            if r.get("status") == "failed"
        ]

        if failed_tasks:
            task_ids = [r.get("task_id") for r in failed_tasks]
            return f"请重新处理失败的任务: {task_ids}。分析失败原因并给出改进方案。"

        # 质量不足，继续优化
        return f"请基于以下结果进行优化。质量评分: {result.get('quality_score', 0)}/100。建议: {result.get('recommendations', [])}"

    def _merge_chain_results(self, all_results: List[Dict[str, Any]], chain_count: int) -> Dict[str, Any]:
        """
        合并多轮推理结果

        Args:
            all_results: 所有轮次的结果
            chain_count: 总轮数

        Returns:
            Dict: 合并后的结果
        """
        self.logger.info(f"\n合并 {chain_count} 轮推理结果...")

        # 取最后一轮的有效结果
        final_result = all_results[-1].get("result", {})

        # 添加推理链信息
        final_result["chain_count"] = chain_count
        final_result["all_chains"] = [
            {
                "chain": r.get("chain"),
                "quality_score": r.get("result", {}).get("quality_score", 0),
                "success_rate": r.get("result", {}).get("summary", {}).get("success_rate", "0%")
            }
            for r in all_results
        ]

        # 统计整体成功率
        total_success = sum(
            r.get("result", {}).get("summary", {}).get("completed", 0)
            for r in all_results
        )
        total_tasks = sum(
            r.get("result", {}).get("summary", {}).get("total", 0)
            for r in all_results
        )

        final_result["overall_success_rate"] = f"{total_success/total_tasks*100:.1f}%" if total_tasks > 0 else "0%"

        return final_result

    def _log_result_summary(self, result: Dict[str, Any]):
        """打印结果摘要"""
        summary = result.get("summary", {})

        self.logger.info(f"\n最终结果摘要:")
        self.logger.info(f"  状态: {result.get('status', 'unknown')}")
        self.logger.info(f"  总任务数: {summary.get('total', 0)}")
        self.logger.info(f"  成功: {summary.get('completed', 0)}")
        self.logger.info(f"  失败: {summary.get('failed', 0)}")
        self.logger.info(f"  成功率: {summary.get('success_rate', '0%')}")
        self.logger.info(f"  质量评分: {result.get('quality_score', 0)}/100")
        self.logger.info(f"  总耗时: {result.get('total_time', '0秒')}")

        # 打印建议
        recommendations = result.get("recommendations", [])
        if recommendations:
            self.logger.info(f"\n改进建议:")
            for rec in recommendations:
                self.logger.info(f"  [{rec.get('priority', 'low')}] {rec.get('message', '')}")

    def get_stats(self) -> Dict[str, Any]:
        """获取管理器统计信息"""
        return {
            "execution_count": self.execution_count,
            "total_chain_length": self.total_chain_length,
            "planner_stats": self.planner.get_stats(),
            "executor_stats": self.executor.get_execution_stats(),
            "message_bus_size": self.message_bus.get_queue_size()
        }

    def reset(self):
        """重置管理器状态"""
        self.execution_count = 0
        self.total_chain_length = 0
        self.logger.info("AgentManager 已重置")