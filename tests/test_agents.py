"""
Agent单元测试
测试各个Agent的基本功能
"""

import unittest
from agents import PlannerAgent, ExecutorAgent, ReporterAgent

class TestAgents(unittest.TestCase):
    """Agent测试类"""

    def setUp(self):
        """测试前准备"""
        self.planner = PlannerAgent(api_key=None)
        self.executor = ExecutorAgent(api_key=None)
        self.reporter = ReporterAgent(api_key=None)

    def test_planner_basic(self):
        """测试Planner基本功能"""
        result = self.planner.execute({
            "input": "帮我写一个用户登录功能",
            "context": {}
        })

        self.assertEqual(result.get("status"), "success")
        self.assertIn("subtasks", result)
        self.assertGreater(len(result.get("subtasks", [])), 0)

    def test_planner_intent_detection(self):
        """测试Planner意图识别"""
        # 测试代码类型
        intent = self.planner._detect_type_from_keywords("帮我写代码")
        self.assertEqual(intent, "coding")

        # 测试分析类型
        intent = self.planner._detect_type_from_keywords("分析这个问题")
        self.assertEqual(intent, "analysis")

    def test_planner_task_decomposition(self):
        """测试Planner任务分解"""
        tasks = self.planner._default_decomposition("coding", "写一个登录功能")
        self.assertGreater(len(tasks), 0)
        self.assertTrue(all("id" in t for t in tasks))
        self.assertTrue(all("description" in t for t in tasks))

    def test_executor_simple_task(self):
        """测试Executor执行简单任务"""
        result = self.executor.execute({
            "subtask": {
                "id": 1,
                "type": "planning",
                "description": "制定计划",
                "priority": 1,
                "dependencies": []
            },
            "context": {},
            "previous_results": []
        })

        self.assertEqual(result.get("status"), "success")
        self.assertEqual(result.get("task_id"), 1)

    def test_executor_with_dependencies(self):
        """测试Executor依赖处理"""
        # 依赖未满足的任务
        result = self.executor.execute({
            "subtask": {
                "id": 2,
                "type": "coding",
                "description": "编写代码",
                "priority": 2,
                "dependencies": [1]  # 依赖任务1
            },
            "context": {},
            "previous_results": []  # 没有完成任何任务
        })

        self.assertEqual(result.get("status"), "skipped")

    def test_executor_stats(self):
        """测试Executor统计"""
        stats = self.executor.get_execution_stats()
        self.assertIn("total_tasks", stats)
        self.assertIn("success_rate", stats)

    def test_reporter_summary_generation(self):
        """测试Reporter摘要生成"""
        summary = self.reporter._generate_summary(
            [
                {"status": "success", "task_id": 1, "execution_time": 1.5},
                {"status": "success", "task_id": 2, "execution_time": 2.0},
                {"status": "failed", "task_id": 3, "execution_time": 0.5}
            ],
            {}
        )

        self.assertEqual(summary.get("total"), 3)
        self.assertEqual(summary.get("completed"), 2)
        self.assertEqual(summary.get("failed"), 1)

    def test_reporter_quality_assessment(self):
        """测试Reporter质量评估"""
        score = self.reporter._assess_quality(
            [
                {"status": "success"},
                {"status": "success"},
                {"status": "failed"}
            ],
            {"completed": 2, "total": 3, "failed": 1, "skipped": 0}
        )

        self.assertLess(score, 100)
        self.assertGreaterEqual(score, 0)

    def test_agent_think(self):
        """测试Agent思考过程"""
        # Planner思考
        thought = self.planner.think("分析用户需求")
        self.assertIsNotNone(thought)

        # Executor思考
        thought = self.executor.think("执行任务")
        self.assertIsNotNone(thought)

        # Reporter思考
        thought = self.reporter.think("汇总结果")
        self.assertIsNotNone(thought)

if __name__ == "__main__":
    unittest.main()