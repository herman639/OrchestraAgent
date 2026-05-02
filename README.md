# MiniMax MultiAgent Framework

基于 MiniMax API 的多Agent协作任务处理系统。

## 项目简介

本项目实现了一个完整的多Agent协作框架，模拟专业团队的分工协作模式。系统包含三个核心Agent，每个Agent都有独立的任务处理能力和智能决策逻辑。

- **Planner Agent** - 任务策划，负责分析用户需求并分解为可执行的子任务
- **Executor Agent** - 任务执行，调用AI模型完成具体工作，支持多种任务类型
- **Reporter Agent** - 结果汇总，整合所有Agent输出生成完整报告

## 核心架构

```
┌─────────────────────────────────────────────────────────┐
│                      用户输入                           │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│                  Planner Agent                          │
│  ┌─────────────────────────────────────────────────┐    │
│  │ • 意图分析（Intent Analysis）                   │    │
│  │ • 任务分解（Task Decomposition）               │    │
│  │ • 优先级排序（Priority Ranking）               │    │
│  └─────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
                            │
            ┌───────────────┼───────────────┐
            ▼               ▼               ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│  Executor 1     │ │  Executor 2     │ │  Executor N     │
│  (任务1)        │ │  (任务2)        │ │  (任务N)        │
└─────────────────┘ └─────────────────┘ └─────────────────┘
            │               │               │
            └───────────────┼───────────────┘
                            ▼
┌─────────────────────────────────────────────────────────┐
│                  Reporter Agent                         │
│  ┌─────────────────────────────────────────────────┐    │
│  │ • 结果整合（Result Integration）               │    │
│  │ • 质量评估（Quality Assessment）               │    │
│  │ • 报告生成（Report Generation）                │    │
│  └─────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│                      最终报告                           │
└─────────────────────────────────────────────────────────┘
```

## 功能特性

### 多Agent协作
- 三个独立Agent，各司其职
- Agent间支持消息传递和状态共享
- 完整的错误处理和恢复机制

### 长链推理
- 支持多轮迭代推理
- 自动评估任务完成状态
- 智能决策是否继续推理链

### 任务管理
- 任务优先级自动排序
- 支持任务依赖关系
- 实时任务状态跟踪

### API集成
- 支持MiniMax API调用
- 灵活的配置管理
- 详细的日志记录

## 安装

```bash
# 克隆项目
git clone https://github.com/YOUR_USERNAME/MultiAgentFramework.git
cd MultiAgentFramework

# 安装依赖
pip install -r requirements.txt
```

## 配置

在项目根目录创建 `.env` 文件：

```bash
MINIMAX_API_KEY=your-api-key-here
MINIMAX_API_BASE=https://api.minimax.chat/v1
```

## 使用

### 基本使用

```python
from core.agent_manager import AgentManager

# 初始化（需要API Key）
manager = AgentManager(api_key="your-api-key")

# 执行任务
result = manager.run("帮我写一个用户登录功能")

# 获取报告
print(result["final_report"])
```

### 长链推理模式

```python
# 复杂任务需要多轮迭代
result = manager.run_chain("分析这个项目的技术架构", max_chain=5)
```

### 自定义Agent

```python
from agents.base_agent import BaseAgent

class CustomAgent(BaseAgent):
    def execute(self, task):
        # 自定义执行逻辑
        return {"status": "success", "result": "..."}
```

## 项目结构

```
MultiAgentFramework/
├── agents/                    # Agent模块
│   ├── __init__.py
│   ├── base_agent.py         # Agent基类
│   ├── planner_agent.py      # 任务策划Agent
│   ├── executor_agent.py     # 任务执行Agent
│   └── reporter_agent.py     # 结果汇总Agent
├── core/                     # 核心模块
│   ├── __init__.py
│   ├── agent_manager.py     # Agent协调器
│   ├── message_bus.py        # 消息总线
│   └── task_scheduler.py     # 任务调度器
├── utils/                    # 工具模块
│   ├── __init__.py
│   ├── logger.py            # 日志工具
│   ├── config.py            # 配置管理
│   └── api_client.py        # API客户端
├── tests/                    # 测试模块
│   ├── __init__.py
│   ├── test_agents.py
│   ├── test_manager.py
│   └── test_integration.py
├── main.py                   # 入口文件
├── config.py                 # 配置文件
├── requirements.txt          # 依赖列表
├── README.md                 # 说明文档
└── LICENSE                  # 许可证
```

## 工作流程

### 1. 任务输入
用户通过 `AgentManager.run()` 输入任务需求

### 2. 任务规划（Planner）
- 解析用户意图
- 分析任务复杂度
- 分解为子任务
- 确定执行优先级

### 3. 任务执行（Executor）
- 按优先级执行子任务
- 调用API处理复杂任务
- 收集执行结果
- 处理异常情况

### 4. 结果汇总（Reporter）
- 整合所有子任务结果
- 评估任务完成质量
- 生成最终报告
- 提供改进建议

## API额度申请说明

本项目展示了一个完整的**多Agent协作系统**，包含以下核心能力：

### 1. 多Agent协作架构
- 三个独立Agent（Planner/Executor/Reporter）
- Agent间消息传递机制
- 共享状态管理

### 2. 长链推理能力
- 支持多轮迭代推理（最多5轮）
- 自动评估任务完成状态
- 智能决策是否继续

### 3. 模块化设计
- 清晰的Agent接口定义
- 灵活的任务调度
- 可扩展的API集成

### 4. 实际应用场景
- 复杂任务分解与执行
- 多步骤工作流自动化
- 智能报告生成

## 测试

```bash
# 运行所有测试
pytest tests/

# 运行特定测试
pytest tests/test_agents.py

# 查看测试覆盖率
pytest --cov=. tests/
```

## 示例输出

```
[2026-05-02 10:30:00] [Planner] 开始分析用户需求...
[2026-05-02 10:30:01] [Planner] 任务分解完成，共 3 个子任务
[2026-05-02 10:30:02] [Executor] 开始执行任务: 分析需求，制定执行计划
[2026-05-02 10:30:03] [Executor] 任务执行完成
[2026-05-02 10:30:04] [Executor] 开始执行任务: 编写代码实现功能
[2026-05-02 10:30:05] [Executor] 任务执行完成
[2026-05-02 10:30:06] [Reporter] 开始汇总结果...
[2026-05-02 10:30:07] [Reporter] 报告生成完成

==================================================
最终报告
==================================================

原始请求: 帮我写一个用户登录功能

执行摘要:
  总任务数: 3
  成功: 3
  失败: 0

详细结果:

  [任务 1]
    类型: planning
    状态: success
    结果: 计划制定完成，优先级已确认

  [任务 2]
    类型: coding
    状态: success
    结果: 代码编写完成，逻辑已实现

  [任务 3]
    类型: testing
    状态: success
    结果: 测试执行完成，覆盖率达标

==================================================
执行摘要:
  总任务数: 3
  成功: 3
  失败: 0
  成功率: 100.0%
```

## 贡献

欢迎提交Issue和Pull Request！

## 许可证

MIT License

## 联系方式

- GitHub: [Your GitHub Profile](https://github.com/YOUR_USERNAME)
- Email: your.email@example.com