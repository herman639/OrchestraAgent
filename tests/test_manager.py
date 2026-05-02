"""
AgentManager单元测试
测试多Agent协作流程
"""

import unittest
from core.agent_manager import AgentManager

class TestManager(unittest.TestCase):
    """AgentManager测试类"""

    def setUp(self):
        """测试前准备"""
        self.manager = AgentManager(api_key=None)

    def test_manager_init(self):
        """测试管理器初始化"""
        self.assertIsNotNone(self.manager.planner)
        self.assertIsNotNone(self.manager.executor)
        self.assertIsNotNone(self.manager.reporter)

    def test_basic_run(self):
        """测试基本执行流程"""
        result = self.manager.run("帮我写一个用户登录功能")

        self.assertEqual(result.get("status"), "success")
        self.assertIn("original_input", result)
        self.assertIn("planning_result", result)
        self.assertIn("task_results", result)
        self.assertIn("final_report", result)

    def test_run_chain(self):
        """测试长链推理"""
        result = self.manager.run_chain("复杂的多步骤任务", max_chain=3)

        self.assertEqual(result.get("status"), "success")
        self.assertIn("chain_count", result)

    def test_run_parallel(self):
        """测试并行执行"""
        tasks = [
            "任务1",
            "任务2",
            "任务3"
        ]

        results = self.manager.run_parallel(tasks)

        self.assertEqual(len(results), 3)
        self.assertTrue(all(r.get("status") == "success" for r in results))

    def test_stats(self):
        """测试统计信息"""
        stats = self.manager.get_stats()

        self.assertIn("execution_count", stats)
        self.assertIn("planner_stats", stats)
        self.assertIn("executor_stats", stats)

    def test_reset(self):
        """测试重置功能"""
        # 先执行一些任务
        self.manager.run("测试任务")

        # 重置
        self.manager.reset()

        # 验证重置成功
        stats = self.manager.get_stats()
        self.assertEqual(stats.get("execution_count"), 0)

    def test_should_continue(self):
        """测试继续推理判断"""
        # 有失败任务，应该继续
        result = {
            "summary": {"failed": 1, "completed": 2, "total": 3},
            "quality_score": 50
        }
        self.assertTrue(self.manager._should_continue(result))

        # 质量太低，应该继续
        result = {
            "summary": {"failed": 0, "completed": 3, "total": 3},
            "quality_score": 60
        }
        self.assertTrue(self.manager._should_continue(result))

        # 都满足，不需要继续
        result = {
            "summary": {"failed": 0, "completed": 3, "total": 3},
            "quality_score": 90
        }
        self.assertFalse(self.manager._should_continue(result))

    def test_generate_next_input(self):
        """测试生成下一轮输入"""
        # 有失败任务
        result = {
            "task_results": [
                {"task_id": 1, "status": "success"},
                {"task_id": 2, "status": "failed"}
            ],
            "quality_score": 50
        }

        next_input = self.manager._generate_next_input(result)
        self.assertIn("失败", next_input)

    def test_result_summary_logging(self):
        """测试结果日志输出"""
        result = self.manager.run("测试任务")

        # 验证结果包含所有必要字段
        self.assertIn("summary", result)
        summary = result.get("summary", {})
        self.assertIn("total", summary)
        self.assertIn("completed", summary)
        self.assertIn("failed", summary)
        self.assertIn("success_rate", summary)

if __name__ == "__main__":
    unittest.main()