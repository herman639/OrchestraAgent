"""
Reporter Agent - 结果汇总Agent
负责整合所有输出，生成完整报告
"""

from typing import Dict, Any, List
import time
from .base_agent import BaseAgent

class ReporterAgent(BaseAgent):
    """
    结果汇总Agent

    职责：
    - 结果整合：收集并整合所有子任务结果
    - 质量评估：评估整体任务完成质量
    - 报告生成：生成结构化的最终报告
    - 建议提供：提供改进建议和下一步行动
    """

    def __init__(self, api_key: str = None, api_base: str = None, model: str = "MiniMax-Text-01"):
        super().__init__("Reporter Agent", api_key, api_base, model)
        self.report_history = []

    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        汇总所有子任务结果，生成最终报告

        Args:
            task: {
                "subtask_results": [...],  # 子任务结果列表
                "original_request": "...",  # 原始请求
                "planning_result": {...},   # 规划阶段的结果
                "execution_stats": {...}    # 执行统计信息
            }

        Returns:
            {
                "status": "success",
                "report": "完整报告内容",
                "summary": {...},  # 执行摘要
                "quality_score": 85,  # 质量评分
                "recommendations": [...]  # 改进建议
            }
        """
        self.log("开始汇总结果...")
        self.update_status("generating_report")

        subtask_results = task.get("subtask_results", [])
        original_request = task.get("original_request", "")
        planning_result = task.get("planning_result", {})
        execution_stats = task.get("execution_stats", {})

        # 生成执行摘要
        summary = self._generate_summary(subtask_results, planning_result)
        self.log(f"执行摘要生成完成: {summary.get('success_rate', '0%')}")

        # 生成报告内容
        report = self._generate_report(
            original_request,
            subtask_results,
            planning_result,
            summary
        )
        self.log("报告内容生成完成")

        # 质量评估
        quality_score = self._assess_quality(subtask_results, summary)
        self.log(f"质量评分: {quality_score}/100")

        # 生成建议
        recommendations = self._generate_recommendations(
            subtask_results,
            summary,
            quality_score
        )
        self.log(f"改进建议生成完成: {len(recommendations)} 条")

        # 更新统计
        self.task_count += 1

        # 记录报告历史
        self.report_history.append({
            "timestamp": time.time(),
            "original_request": original_request,
            "quality_score": quality_score,
            "summary": summary
        })

        self.update_status("idle")

        return {
            "status": "success",
            "report": report,
            "summary": summary,
            "quality_score": quality_score,
            "recommendations": recommendations,
            "total_tasks": len(subtask_results),
            "completed_tasks": summary.get("completed", 0),
            "failed_tasks": summary.get("failed", 0)
        }

    def _generate_summary(
        self,
        subtask_results: List[Dict[str, Any]],
        planning_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        生成执行摘要

        Args:
            subtask_results: 子任务结果列表
            planning_result: 规划结果

        Returns:
            Dict: 执行摘要
        """
        total = len(subtask_results)
        completed = sum(1 for r in subtask_results if r.get("status") == "success")
        failed = sum(1 for r in subtask_results if r.get("status") == "failed")
        skipped = sum(1 for r in subtask_results if r.get("status") == "skipped")

        success_rate = f"{completed/total*100:.1f}%" if total > 0 else "0%"

        # 计算总执行时间
        total_time = sum(r.get("execution_time", 0) for r in subtask_results)
        avg_time = total_time / total if total > 0 else 0

        # 任务类型统计
        task_types = {}
        for r in subtask_results:
            task_type = r.get("task_type", "unknown")
            task_types[task_type] = task_types.get(task_type, 0) + 1

        return {
            "total": total,
            "completed": completed,
            "failed": failed,
            "skipped": skipped,
            "success_rate": success_rate,
            "total_execution_time": f"{total_time:.2f}秒",
            "average_execution_time": f"{avg_time:.2f}秒",
            "task_types": task_types,
            "planner_efficiency": planning_result.get("total_tasks", total)
        }

    def _generate_report(
        self,
        original_request: str,
        subtask_results: List[Dict[str, Any]],
        planning_result: Dict[str, Any],
        summary: Dict[str, Any]
    ) -> str:
        """
        生成完整报告

        Args:
            original_request: 原始请求
            subtask_results: 子任务结果
            planning_result: 规划结果
            summary: 执行摘要

        Returns:
            str: 报告内容
        """
        # 调用API生成报告
        if self.api_key:
            return self._generate_ai_report(
                original_request,
                subtask_results,
                summary
            )

        # 本地生成报告
        return self._generate_local_report(
            original_request,
            subtask_results,
            planning_result,
            summary
        )

    def _generate_ai_report(
        self,
        original_request: str,
        subtask_results: List[Dict[str, Any]],
        summary: Dict[str, Any]
    ) -> str:
        """使用AI生成报告"""
        # 构建结果摘要
        results_summary = []
        for r in subtask_results:
            results_summary.append(
                f"任务{r.get('task_id')}: [{r.get('task_type')}] {r.get('status')}"
            )

        prompt = f"""你是一个专业的报告生成专家。

请根据以下执行结果生成一份完整的报告：

【原始请求】
{original_request}

【执行摘要】
- 总任务数: {summary.get('total', 0)}
- 成功: {summary.get('completed', 0)}
- 失败: {summary.get('failed', 0)}
- 成功率: {summary.get('success_rate', '0%')}
- 总执行时间: {summary.get('total_execution_time', '0秒')}

【子任务结果】
{chr(10).join(results_summary)}

请生成一份结构化的报告，包含：
1. 执行概述
2. 详细结果（每个子任务）
3. 质量评估
4. 总结与建议

报告语言：中文
格式：Markdown
"""

        return self.call_api(prompt, max_tokens=4096)

    def _generate_local_report(
        self,
        original_request: str,
        subtask_results: List[Dict[str, Any]],
        planning_result: Dict[str, Any],
        summary: Dict[str, Any]
    ) -> str:
        """本地生成报告"""
        lines = []

        # 分隔线
        separator = "=" * 60

        lines.append(separator)
        lines.append("                    最终执行报告")
        lines.append(separator)
        lines.append("")

        # 原始请求
        lines.append("【原始请求】")
        lines.append(f"  {original_request}")
        lines.append("")

        # 执行摘要
        lines.append("【执行摘要】")
        lines.append(f"  总任务数: {summary.get('total', 0)}")
        lines.append(f"  成功: {summary.get('completed', 0)}")
        lines.append(f"  失败: {summary.get('failed', 0)}")
        lines.append(f"  跳过: {summary.get('skipped', 0)}")
        lines.append(f"  成功率: {summary.get('success_rate', '0%')}")
        lines.append(f"  总执行时间: {summary.get('total_execution_time', '0秒')}")
        lines.append(f"  平均执行时间: {summary.get('average_execution_time', '0秒')}")
        lines.append("")

        # 任务类型统计
        lines.append("【任务类型分布】")
        task_types = summary.get("task_types", {})
        for task_type, count in task_types.items():
            lines.append(f"  - {task_type}: {count}个")
        lines.append("")

        # 详细结果
        lines.append("【详细结果】")
        for i, result in enumerate(subtask_results, 1):
            task_id = result.get("task_id", i)
            task_type = result.get("task_type", "unknown")
            status = result.get("status", "unknown")
            exec_time = result.get("execution_time", 0)

            status_icon = "✓" if status == "success" else "✗" if status == "failed" else "→"

            lines.append(f"  {status_icon} [任务 {task_id}] {task_type}")
            lines.append(f"      状态: {status}")
            lines.append(f"      耗时: {exec_time:.2f}秒")

            if status == "success":
                result_text = result.get("result", "")[:200]
                if result_text:
                    lines.append(f"      结果: {result_text}...")
            elif status == "failed":
                lines.append(f"      错误: {result.get('result', '未知错误')}")

            lines.append("")

        # 报告结尾
        lines.append(separator)
        lines.append(f"  报告生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(separator)

        return "\n".join(lines)

    def _assess_quality(
        self,
        subtask_results: List[Dict[str, Any]],
        summary: Dict[str, Any]
    ) -> int:
        """
        评估任务完成质量

        Args:
            subtask_results: 子任务结果
            summary: 执行摘要

        Returns:
            int: 质量评分 (0-100)
        """
        base_score = 100

        # 成功率扣分
        success_rate = summary.get("completed", 0) / summary.get("total", 1)
        base_score = int(base_score * success_rate)

        # 失败任务扣分
        failed_count = summary.get("failed", 0)
        base_score -= failed_count * 10

        # 跳过任务扣分
        skipped_count = summary.get("skipped", 0)
        base_score -= skipped_count * 5

        # 扣分底线
        return max(0, min(100, base_score))

    def _generate_recommendations(
        self,
        subtask_results: List[Dict[str, Any]],
        summary: Dict[str, Any],
        quality_score: int
    ) -> List[Dict[str, str]]:
        """
        生成改进建议

        Args:
            subtask_results: 子任务结果
            summary: 执行摘要
            quality_score: 质量评分

        Returns:
            List: 建议列表
        """
        recommendations = []

        # 基于质量评分
        if quality_score < 60:
            recommendations.append({
                "priority": "high",
                "type": "quality",
                "message": "质量评分较低，建议重新执行失败的任务"
            })

        # 基于失败任务
        failed_tasks = [r for r in subtask_results if r.get("status") == "failed"]
        if failed_tasks:
            task_ids = [r.get("task_id") for r in failed_tasks]
            recommendations.append({
                "priority": "high",
                "type": "retry",
                "message": f"任务 {task_ids} 执行失败，建议重试或修改策略"
            })

        # 基于成功率
        success_rate_str = summary.get("success_rate", "0%")
        success_rate = float(success_rate_str.replace("%", ""))
        if success_rate < 80:
            recommendations.append({
                "priority": "medium",
                "type": "optimization",
                "message": "成功率低于80%，建议优化任务分解策略"
            })

        # 默认建议
        if not recommendations:
            recommendations.append({
                "priority": "low",
                "type": "improvement",
                "message": "任务执行良好，可考虑优化执行效率"
            })

        return recommendations

    def think(self, context: str) -> str:
        """
        Reporter的思考过程

        整合分析所有结果，提炼关键信息
        """
        prompt = f"""你是一个专业的报告分析专家。

当前任务上下文：
{context}

请进行深度分析：

1. 【结果整合】
   - 哪些结果是有效的？
   - 结果之间有什么关联？

2. 【质量评估】
   - 整体完成质量如何？
   - 有哪些亮点和不足？

3. 【价值提炼】
   - 核心产出是什么？
   - 有什么关键发现？

4. 【改进建议】
   - 如何提升质量？
   - 下一步行动建议？

请给出详细的分析报告。"""

        return self.call_api(prompt)

    def generate_diff_report(
        self,
        previous_report: Dict[str, Any],
        current_report: Dict[str, Any]
    ) -> str:
        """
        生成对比报告

        Args:
            previous_report: 之前的报告
            current_report: 当前的报告

        Returns:
            str: 对比报告
        """
        prev_quality = previous_report.get("quality_score", 0)
        curr_quality = current_report.get("quality_score", 0)

        quality_diff = curr_quality - prev_quality
        quality_change = "提升" if quality_diff > 0 else "下降" if quality_diff < 0 else "持平"

        lines = [
            "=" * 50,
            "                  对比报告",
            "=" * 50,
            "",
            f"上次质量评分: {prev_quality}",
            f"本次质量评分: {curr_quality}",
            f"变化: {abs(quality_diff)}分 ({quality_change})",
            "",
            "各指标对比:",
            f"  总任务数: {previous_report.get('total_tasks', 0)} → {current_report.get('total_tasks', 0)}",
            f"  成功率: {previous_report.get('summary', {}).get('success_rate', '0%')} → {current_report.get('summary', {}).get('success_rate', '0%')}",
            "",
            "=" * 50
        ]

        return "\n".join(lines)

    def get_report_history(self) -> List[Dict[str, Any]]:
        """获取报告历史"""
        return self.report_history