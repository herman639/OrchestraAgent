"""
Planner Agent - 任务策划Agent
负责分析用户需求，将复杂任务分解为可执行的子任务
"""

from typing import Dict, Any, List
from .base_agent import BaseAgent
import json

class PlannerAgent(BaseAgent):
    """
    任务策划Agent

    职责：
    - 意图分析：理解用户的真实需求
    - 任务分解：将复杂任务拆分为简单子任务
    - 优先级排序：确定任务执行顺序
    - 资源评估：评估任务复杂度和建议执行策略
    """

    def __init__(self, api_key: str = None, api_base: str = None, model: str = "MiniMax-Text-01"):
        super().__init__("Planner Agent", api_key, api_base, model)
        self.decomposition_rules = self._load_decomposition_rules()

    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        分析用户需求，分解为可执行的子任务

        Args:
            task: {"input": "用户原始需求", "context": "上下文信息"}

        Returns:
            {
                "status": "success",
                "intent": "意图分析结果",
                "subtasks": [{"id": 1, "type": "...", "description": "...", "priority": 1}, ...],
                "strategy": "执行策略建议",
                "estimated_time": "预估时间"
            }
        """
        self.log("开始分析用户需求...")
        self.update_status("analyzing")

        user_input = task.get("input", "")
        context = task.get("context", {})

        # 1. 意图分析
        intent = self._analyze_intent(user_input)
        self.log(f"意图分析完成: {intent.get('type', 'unknown')}")

        # 2. 任务分解
        subtasks = self._decompose_task(user_input, intent)
        self.log(f"任务分解完成，共 {len(subtasks)} 个子任务")

        # 3. 优先级排序
        prioritized_tasks = self._prioritize_tasks(subtasks)
        self.log("任务优先级排序完成")

        # 4. 策略生成
        strategy = self._generate_strategy(intent, prioritized_tasks)

        self.task_count += 1
        self.update_status("idle")

        return {
            "status": "success",
            "intent": intent,
            "subtasks": prioritized_tasks,
            "strategy": strategy,
            "total_tasks": len(prioritized_tasks),
            "estimated_time": self._estimate_time(prioritized_tasks)
        }

    def _analyze_intent(self, user_input: str) -> Dict[str, Any]:
        """
        分析用户意图

        Args:
            user_input: 用户输入

        Returns:
            Dict: 意图分析结果
        """
        # 调用API进行意图分析
        prompt = f"""分析以下用户需求的意图：

用户输入：{user_input}

请分析并返回JSON格式的结果：
{{
    "type": "任务类型（coding/creative/writing/analysis/review/other）",
    "complexity": "复杂度（low/medium/high）",
    "domain": "领域",
    "keywords": ["关键词列表"],
    "constraints": ["约束条件"],
    "expected_output": "期望输出"
}}

只返回JSON，不要其他内容。"""

        result = self.call_api(prompt)

        try:
            # 尝试解析JSON
            return json.loads(result)
        except:
            # 默认值
            return {
                "type": self._detect_type_from_keywords(user_input),
                "complexity": "medium",
                "domain": "general",
                "keywords": user_input.split(),
                "constraints": [],
                "expected_output": "任务完成结果"
            }

    def _detect_type_from_keywords(self, text: str) -> str:
        """从关键词检测任务类型"""
        text_lower = text.lower()

        if any(k in text_lower for k in ["写", "创建", "开发", "实现"]):
            return "coding"
        elif any(k in text_lower for k in ["分析", "研究", "调查"]):
            return "analysis"
        elif any(k in text_lower for k in ["优化", "改进", "提升"]):
            return "optimization"
        elif any(k in text_lower for k in ["审查", "检查", "测试"]):
            return "review"
        else:
            return "general"

    def _decompose_task(self, user_input: str, intent: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        任务分解

        Args:
            user_input: 用户输入
            intent: 意图分析结果

        Returns:
            List: 子任务列表
        """
        task_type = intent.get("type", "general")
        complexity = intent.get("complexity", "medium")

        # 调用API进行任务分解
        prompt = f"""将以下任务分解为可执行的子任务：

任务：{user_input}
类型：{task_type}
复杂度：{complexity}

请分解为3-7个子任务，每个子任务包含：
- id: 任务编号
- type: 任务类型（planning/coding/testing/writing/analysis）
- description: 任务描述
- priority: 优先级（1-5，1最高）
- dependencies: 依赖任务ID列表

返回JSON格式的数组，不要其他内容。"""

        result = self.call_api(prompt)

        try:
            subtasks = json.loads(result)
            if isinstance(subtasks, list):
                return subtasks
        except:
            pass

        # 默认分解逻辑
        return self._default_decomposition(task_type, user_input)

    def _default_decomposition(self, task_type: str, user_input: str) -> List[Dict[str, Any]]:
        """默认任务分解逻辑"""
        base_tasks = []

        if task_type == "coding":
            base_tasks = [
                {"id": 1, "type": "planning", "description": "分析需求，制定代码方案", "priority": 1, "dependencies": []},
                {"id": 2, "type": "coding", "description": "编写核心代码", "priority": 2, "dependencies": [1]},
                {"id": 3, "type": "testing", "description": "编写测试用例", "priority": 3, "dependencies": [2]},
                {"id": 4, "type": "review", "description": "代码审查和优化", "priority": 4, "dependencies": [3]}
            ]
        elif task_type == "analysis":
            base_tasks = [
                {"id": 1, "type": "planning", "description": "确定分析框架和方法", "priority": 1, "dependencies": []},
                {"id": 2, "type": "analysis", "description": "收集和整理数据", "priority": 2, "dependencies": [1]},
                {"id": 3, "type": "analysis", "description": "执行分析和建模", "priority": 3, "dependencies": [2]},
                {"id": 4, "type": "writing", "description": "生成分析报告", "priority": 4, "dependencies": [3]}
            ]
        else:
            base_tasks = [
                {"id": 1, "type": "planning", "description": "理解需求和目标", "priority": 1, "dependencies": []},
                {"id": 2, "type": "general", "description": "执行主要任务", "priority": 2, "dependencies": [1]},
                {"id": 3, "type": "review", "description": "验证和优化结果", "priority": 3, "dependencies": [2]}
            ]

        return base_tasks

    def _prioritize_tasks(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        任务优先级排序

        Args:
            tasks: 原始任务列表

        Returns:
            List: 排序后的任务列表
        """
        # 按优先级排序
        sorted_tasks = sorted(tasks, key=lambda x: x.get("priority", 5))

        # 重新编号
        for i, task in enumerate(sorted_tasks):
            task["order"] = i + 1

        return sorted_tasks

    def _generate_strategy(self, intent: Dict[str, Any], tasks: List[Dict[str, Any]]) -> str:
        """
        生成执行策略

        Args:
            intent: 意图分析结果
            tasks: 任务列表

        Returns:
            str: 策略建议
        """
        complexity = intent.get("complexity", "medium")
        task_count = len(tasks)

        if complexity == "high":
            return f"高复杂度任务（{task_count}个子任务），建议使用长链推理模式，分步执行并实时监控进度。"
        elif complexity == "medium":
            return f"中等复杂度任务（{task_count}个子任务），标准执行流程，定期检查点。"
        else:
            return f"低复杂度任务（{task_count}个子任务），快速执行模式。"

    def _estimate_time(self, tasks: List[Dict[str, Any]]) -> str:
        """预估执行时间"""
        base_time = len(tasks) * 5  # 每个任务基础5分钟
        return f"约 {base_time} 分钟"

    def _load_decomposition_rules(self) -> Dict[str, Any]:
        """加载任务分解规则"""
        return {
            "coding": ["分析需求", "设计方案", "编写代码", "测试验证", "优化完善"],
            "analysis": ["确定目标", "收集数据", "处理分析", "得出结论", "报告总结"],
            "writing": ["确定主题", "收集素材", "拟定大纲", "撰写正文", "校对修改"]
        }

    def think(self, context: str) -> str:
        """
        Planner的思考过程

        分析用户意图，决定任务分解策略
        """
        prompt = f"""你是一个专业的任务规划专家。

当前任务上下文：
{context}

请进行深度分析：

1. 【意图识别】用户真正想要的是什么？有没有隐藏的需求？

2. 【复杂度评估】
   - 涉及多少个步骤？
   - 需要哪些专业能力？
   - 可能遇到的风险点？

3. 【分解策略】
   - 分解为哪些子任务？
   - 任务间的依赖关系？
   - 最优执行顺序？

4. 【资源需求】
   - 需要多少时间？
   - 需要什么工具/能力？
   - 有什么约束条件？

请给出详细的分析报告。"""

        return self.call_api(prompt)

    def validate_decomposition(self, tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        验证任务分解的有效性

        Args:
            tasks: 分解后的任务列表

        Returns:
            Dict: 验证结果
        """
        issues = []
        warnings = []

        # 检查任务数量
        if len(tasks) < 1:
            issues.append("任务列表为空")

        if len(tasks) > 10:
            warnings.append("任务数量过多，可能需要进一步分解")

        # 检查优先级连续性
        priorities = [t.get("priority", 0) for t in tasks]
        if len(priorities) > 1 and sorted(priorities) != priorities:
            issues.append("优先级不是连续递增的")

        # 检查依赖关系
        task_ids = {t.get("id") for t in tasks}
        for task in tasks:
            deps = task.get("dependencies", [])
            for dep in deps:
                if dep not in task_ids:
                    issues.append(f"任务 {task.get('id')} 依赖了不存在的任务 {dep}")

        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "warnings": warnings
        }