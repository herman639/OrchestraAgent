"""
MiniMax MultiAgent Framework
多Agent协作任务处理系统

入口文件
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.agent_manager import AgentManager
from utils.config import Config

def print_banner():
    """打印banner"""
    banner = """
    ╔════════════════════════════════════════════════════════╗
    ║                                                        ║
    ║         MiniMax MultiAgent Framework                  ║
    ║                                                        ║
    ║         多Agent协作任务处理系统                        ║
    ║                                                        ║
    ║         版本: 1.0.0                                   ║
    ║                                                        ║
    ╚════════════════════════════════════════════════════════╝
    """
    print(banner)

def print_menu():
    """打印菜单"""
    menu = """
    选择操作：

    1. 标准执行模式（单轮推理）
    2. 长链推理模式（多轮迭代）
    3. 并行执行多个任务
    4. 运行示例任务
    5. 查看系统状态

    0. 退出

    > """
    return input(menu).strip()

def run_demo(manager: AgentManager):
    """运行演示任务"""
    print("\n" + "=" * 60)
    print("运行示例任务")
    print("=" * 60)

    demo_tasks = [
        "帮我写一个用户登录功能，包括前端和后端",
        "分析一下当前互联网行业的发展趋势",
        "帮我优化这段Python代码的性能"
    ]

    print("\n可供选择的演示任务：")
    for i, task in enumerate(demo_tasks, 1):
        print(f"  {i}. {task}")

    choice = input("\n请选择任务编号（1-3），或直接输入自定义任务：").strip()

    if choice.isdigit() and 1 <= int(choice) <= 3:
        user_input = demo_tasks[int(choice) - 1]
    else:
        user_input = choice if choice else demo_tasks[0]

    print(f"\n执行任务: {user_input}\n")

    result = manager.run(user_input)

    print("\n" + result.get("final_report", ""))

    print("\n执行摘要:")
    summary = result.get("summary", {})
    print(f"  总任务数: {summary.get('total', 0)}")
    print(f"  成功: {summary.get('completed', 0)}")
    print(f"  失败: {summary.get('failed', 0)}")
    print(f"  成功率: {summary.get('success_rate', '0%')}")
    print(f"  质量评分: {result.get('quality_score', 0)}/100")
    print(f"  总耗时: {result.get('total_time', '0秒')}")

def run_chain_mode(manager: AgentManager):
    """运行长链推理模式"""
    print("\n" + "=" * 60)
    print("长链推理模式")
    print("=" * 60)

    user_input = input("\n请输入复杂任务：").strip()

    if not user_input:
        print("任务不能为空")
        return

    print(f"\n执行长链推理（最多5轮）...")
    print(f"任务: {user_input}\n")

    result = manager.run_chain(user_input, max_chain=5)

    print("\n" + result.get("final_report", ""))

    print("\n推理链摘要:")
    print(f"  总轮数: {result.get('chain_count', 0)}")
    print(f"  整体成功率: {result.get('overall_success_rate', '0%')}")
    print(f"  质量评分: {result.get('quality_score', 0)}/100")

def run_parallel(manager: AgentManager):
    """运行并行模式"""
    print("\n" + "=" * 60)
    print("并行执行模式")
    print("=" * 60)

    tasks = []
    print("\n请输入任务（输入空行结束）：")

    while True:
        task = input(f"  任务{len(tasks)+1}: ").strip()
        if not task:
            break
        tasks.append(task)

    if not tasks:
        print("没有输入任务")
        return

    print(f"\n并行执行 {len(tasks)} 个任务...\n")

    results = manager.run_parallel(tasks)

    print("\n" + "=" * 60)
    print("并行执行结果汇总")
    print("=" * 60)

    for i, result in enumerate(results, 1):
        summary = result.get("summary", {})
        print(f"\n任务 {i}: {result.get('original_input', '')[:50]}...")
        print(f"  状态: {result.get('status', 'unknown')}")
        print(f"  成功率: {summary.get('success_rate', '0%')}")
        print(f"  质量评分: {result.get('quality_score', 0)}/100")

def show_status(manager: AgentManager):
    """显示系统状态"""
    print("\n" + "=" * 60)
    print("系统状态")
    print("=" * 60)

    stats = manager.get_stats()

    print(f"\n执行统计:")
    print(f"  总执行次数: {stats.get('execution_count', 0)}")
    print(f"  总推理链长度: {stats.get('total_chain_length', 0)}")

    print(f"\nPlanner Agent:")
    planner_stats = stats.get("planner_stats", {})
    print(f"  状态: {planner_stats.get('status', 'unknown')}")
    print(f"  任务数: {planner_stats.get('task_count', 0)}")

    print(f"\nExecutor Agent:")
    executor_stats = stats.get("executor_stats", {})
    print(f"  总任务数: {executor_stats.get('total_tasks', 0)}")
    print(f"  成功: {executor_stats.get('success', 0)}")
    print(f"  失败: {executor_stats.get('failed', 0)}")
    print(f"  成功率: {executor_stats.get('success_rate', '0%')}")
    print(f"  平均执行时间: {executor_stats.get('average_execution_time', '0秒')}")

    print(f"\n消息总线:")
    print(f"  队列大小: {stats.get('message_bus_size', 0)}")

def interactive_mode():
    """交互模式"""
    print_banner()

    # 加载配置
    Config.load_env()

    # 从环境变量或直接设置API Key
    api_key = os.getenv("MINIMAX_API_KEY", "")

    # 初始化管理器（不需要API Key也能运行演示）
    manager = AgentManager(api_key=api_key if api_key else None)

    print("\n欢迎使用 MiniMax MultiAgent Framework！")
    print(f"API Key状态: {'已配置' if api_key else '未配置（演示模式）'}")

    while True:
        try:
            choice = print_menu()

            if choice == "0":
                print("\n感谢使用！再见。\n")
                break

            elif choice == "1":
                user_input = input("\n请输入任务：").strip()
                if user_input:
                    result = manager.run(user_input)
                    print("\n" + result.get("final_report", ""))
                    print("\n执行摘要:")
                    summary = result.get("summary", {})
                    print(f"  成功率: {summary.get('success_rate', '0%')}")
                    print(f"  质量评分: {result.get('quality_score', 0)}/100")

            elif choice == "2":
                run_chain_mode(manager)

            elif choice == "3":
                run_parallel(manager)

            elif choice == "4":
                run_demo(manager)

            elif choice == "5":
                show_status(manager)

            else:
                print("\n无效的选择，请重试。")

        except KeyboardInterrupt:
            print("\n\n操作已取消。")
            continue
        except Exception as e:
            print(f"\n发生错误: {str(e)}")
            continue

def main():
    """主函数"""
    interactive_mode()

if __name__ == "__main__":
    main()