# Agent开发

## 1. Agent基础概念

### 1.1 什么是Agent

AI Agent（智能体）是一个能够：
- **感知环境**：接收信息和状态
- **自主决策**：基于目标和规则做选择
- **执行行动**：调用工具或API完成任务
- **持续学习**：从反馈中改进

```
┌─────────────────────────────────────────────┐
│                   Agent                      │
│  ┌─────────┐    ┌─────────┐    ┌─────────┐  │
│  │ Perception │ → │ Planning  │ → │ Action   │  │
│  └─────────┘    └─────────┘    └─────────┘  │
│       ↑                              ↓       │
│       └──────────────────────────────┘       │
│              Feedback Loop                    │
└─────────────────────────────────────────────┘
```

### 1.2 Agent vs 传统AI

| 特性 | 传统AI | AI Agent |
|------|--------|----------|
| 交互方式 | 单轮问答 | 多轮对话+行动 |
| 能力范围 | 固定功能 | 工具调用+自主决策 |
| 记忆 | 无/有限 | 持久化记忆 |
| 目标导向 | 回答问题 | 完成任务 |

### 1.3 Agent核心组件

```python
class Agent:
    def __init__(self):
        self.profile = "角色定位"
        self.memory = "记忆系统"
        self.planning = "规划能力"
        self.tools = "工具集"
        self.action = "执行引擎"

    def run(self, task):
        # 1. 理解任务
        context = self.perceive(task)
        # 2. 制定计划
        plan = self.plan(context)
        # 3. 执行行动
        result = self.act(plan)
        # 4. 反思学习
        self.reflect(result)
        return result
```

## 2. Agent架构模式

### 2.1 ReAct模式（推理+行动）

**核心思想**：交替进行推理（Reasoning）和行动（Action）

```
Thought: 我需要搜索天气信息
Action: Search[北京天气]
Observation: 北京今天晴天，温度25°C
Thought: 用户需要格式化输出
Action: Final[北京今天晴天，温度25°C]
```

**实现示例：**
```python
def react_agent(query, max_steps=5):
    trajectory = []
    for step in range(max_steps):
        # 推理
        thought = llm.generate(
            f"Query: {query}\n"
            f"History: {trajectory}\n"
            "Thought:"
        )
        trajectory.append(("Thought", thought))

        # 决策行动
        action = parse_action(thought)

        if action.type == "finish":
            return action.content

        # 执行行动
        observation = execute_action(action)
        trajectory.append(("Action", action))
        trajectory.append(("Observation", observation))
```

### 2.2 Plan-and-Execute模式

**分离规划和执行**：

```
阶段1: 规划
Task: "写一个待办事项应用"
Plan:
  1. 分析需求
  2. 设计数据结构
  3. 编写后端API
  4. 编写前端界面
  5. 测试和部署

阶段2: 执行
执行步骤1 → 验证 → 执行步骤2 → 验证 → ...
```

**优势：**
- 更可控的执行流程
- 可以人工审查计划
- 便于调试和重试

### 2.3 多Agent协作

**角色分工模式：**
```
用户请求
    ↓
┌─────────┐
│Manager  │ ← 任务分解、协调
└─────────┘
    ↓
    ├─────────────────────┬───────────────────┐
    ↓                     ↓                   ↓
┌─────────┐        ┌─────────┐         ┌─────────┐
│Researcher│       │Coder    │         │Tester   │
│信息收集  │        │代码编写  │         │测试验证  │
└─────────┘        └─────────┘         └─────────┘
    ↓                     ↓                   ↓
    └─────────────────────┴───────────────────┘
                            ↓
                      ┌─────────┐
                      │Manager  │ ← 整合结果
                      └─────────┘
```

**协作模式：**
| 模式 | 说明 | 适用场景 |
|------|------|----------|
| 层级式 | 上下级关系，管理Agent分配任务 | 复杂项目开发 |
| 平等式 | Agent间协商、投票 | 决策辅助 |
| 流水线 | Agent按顺序处理 | 文档处理流水线 |
| 辩论式 | Agent互相质疑、辩论 | 复杂推理 |

### 2.4 自主循环模式（Autonomous Loop）

```
┌──────────────────────────────────────────────┐
│                                              │
│  ┌─────────┐    ┌─────────┐    ┌─────────┐  │
│  │  目标   │ → │  感知   │ → │  决策   │  │
│  └─────────┘    └─────────┘    └─────────┘  │
│       ↑                              ↓       │
│       │           ┌─────────┐        │       │
│       └───────────│  行动   │────────┘       │
│                   └─────────┘                │
│                        ↓                     │
│                   ┌─────────┐                │
│                   │  反思   │                │
│                   └─────────┘                │
│                        ↓                     │
│                   更新目标/记忆               │
└──────────────────────────────────────────────┘
```

**代表系统**：AutoGPT, BabyAGI

## 3. 工具调用（Tool Calling）

### 3.1 Function Calling

**OpenAI Function Calling：**
```python
import openai

# 定义工具
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定城市的天气",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称"
                    },
                    "unit": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "温度单位"
                    }
                },
                "required": ["city"]
            }
        }
    }
]

# 调用
response = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "北京今天多少度？"}],
    tools=tools
)

# 解析工具调用
tool_call = response.choices[0].message.tool_calls[0]
function_name = tool_call.function.name
arguments = json.loads(tool_call.function.arguments)

# 执行工具
result = get_weather(arguments["city"])

# 返回结果给模型
final_response = client.chat.completions.create(
    model="gpt-4",
    messages=[
        {"role": "user", "content": "北京今天多少度？"},
        response.choices[0].message,
        {
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": json.dumps(result)
        }
    ]
)
```

### 3.2 工具设计原则

**好的工具定义：**
```python
# ✅ 好的设计
{
    "name": "search_database",
    "description": "在用户数据库中搜索，支持按姓名、邮箱、ID查询",
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "搜索关键词，可以是姓名、邮箱或用户ID"
            },
            "limit": {
                "type": "integer",
                "description": "返回结果数量，默认10，最多100",
                "default": 10,
                "minimum": 1,
                "maximum": 100
            }
        },
        "required": ["query"]
    }
}

# ❌ 不好的设计
{
    "name": "db",
    "description": "数据库操作",  # 太模糊
    "parameters": {
        "type": "object",
        "properties": {
            "args": {  # 不明确的参数
                "type": "string"
            }
        }
    }
}
```

### 3.3 常用工具类型

| 工具类型 | 示例 | 使用场景 |
|----------|------|----------|
| 信息检索 | 搜索引擎、数据库查询 | 获取外部信息 |
| 计算工具 | 数学计算、单位转换 | 精确计算 |
| API调用 | 天气、新闻、股票 | 实时数据 |
| 文件操作 | 读写、搜索、分析 | 文档处理 |
| 代码执行 | Python解释器、沙箱 | 代码运行验证 |
| 通信工具 | 邮件、消息发送 | 通知发送 |

### 3.4 工具调用安全

**输入验证：**
```python
def safe_tool_call(tool_name, arguments):
    # 1. 验证工具存在
    if tool_name not in allowed_tools:
        raise ValueError(f"Unknown tool: {tool_name}")

    # 2. 验证参数
    schema = tool_schemas[tool_name]
    validate_schema(arguments, schema)

    # 3. 清理输入
    cleaned = sanitize_input(arguments)

    # 4. 执行（带超时）
    try:
        result = execute_with_timeout(
            tool_functions[tool_name],
            cleaned,
            timeout=30
        )
        return result
    except Exception as e:
        return {"error": str(e)}
```

## 4. 记忆系统

### 4.1 记忆类型

**感官记忆（Sensory Memory）：**
- 临时缓存当前交互
- 容量小、保留时间短

**短期记忆（Working Memory）：**
- 当前对话上下文
- 通过上下文窗口维护

**长期记忆（Long-term Memory）：**
- 持久化存储
- 需要时检索

### 4.2 记忆架构

```
┌─────────────────────────────────────────────┐
│              Agent Memory System            │
│                                             │
│  ┌─────────────────────────────────────┐   │
│  │       Short-term Memory             │   │
│  │   (Conversation Context)            │   │
│  │   - Recent messages                 │   │
│  │   - Current task                    │   │
│  └─────────────────────────────────────┘   │
│                  ↓                          │
│           [Memory Manager]                 │
│                  ↓                          │
│  ┌─────────────────────────────────────┐   │
│  │       Long-term Memory              │   │
│  │                                     │   │
│  │  ┌─────────┐  ┌─────────┐          │   │
│  │  │ Semantic│  │Episodic │          │   │
│  │  │ 知识    │  │ 经历    │          │   │
│  │  │ Vector  │  │ Vector  │          │   │
│  │  │ DB      │  │ DB      │          │   │
│  │  └─────────┘  └─────────┘          │   │
│  └─────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
```

### 4.3 记忆实现

**向量存储：**
```python
from chromadb import Client
from chromadb.utils import embedding_functions

class MemoryStore:
    def __init__(self):
        self.client = Client()
        self.embedding_fn = embedding_functions.OpenAIEmbeddingFunction(
            api_key="...",
            model_name="text-embedding-3-small"
        )

        # 语义记忆（知识）
        self.semantic = self.client.create_collection(
            name="semantic",
            embedding_function=self.embedding_fn
        )

        # 情景记忆（经历）
        self.episodic = self.client.create_collection(
            name="episodic",
            embedding_function=self.embedding_fn
        )

    def add_memory(self, content, memory_type, metadata=None):
        """添加记忆"""
        collection = self.semantic if memory_type == "semantic" else self.episodic
        collection.add(
            documents=[content],
            metadatas=[metadata or {}],
            ids=[str(uuid4())]
        )

    def recall(self, query, memory_type="both", n_results=5):
        """检索相关记忆"""
        results = []
        if memory_type in ["semantic", "both"]:
            results.extend(self.semantic.query(query_texts=[query], n_results=n_results))
        if memory_type in ["episodic", "both"]:
            results.extend(self.episodic.query(query_texts=[query], n_results=n_results))
        return results
```

**记忆索引：**
```python
class MemoryIndex:
    """为记忆创建索引结构"""

    def __init__(self):
        # 时间索引
        self.by_time = SortedDict()

        # 重要性索引
        self.by_importance = []

        # 主题索引
        self.by_topic = defaultdict(list)

        # 实体索引
        self.by_entity = defaultdict(list)

    def index_memory(self, memory):
        """为记忆创建多维度索引"""
        self.by_time[memory.timestamp] = memory
        self.by_importance.append((memory.importance, memory))
        self.by_topic[memory.topic].append(memory)

        # 提取实体
        for entity in extract_entities(memory.content):
            self.by_entity[entity].append(memory)

    def recall_important(self, threshold=0.7):
        """回忆重要记忆"""
        return [m for imp, m in self.by_importance if imp >= threshold]

    def recall_recent(self, hours=24):
        """回忆最近记忆"""
        cutoff = datetime.now() - timedelta(hours=hours)
        return [m for t, m in self.by_time.items() if t >= cutoff]
```

### 4.4 记忆管理策略

**记忆重要性评分：**
```python
def calculate_importance(memory):
    """计算记忆重要性（0-1）"""
    score = 0.0

    # 新近性（越新越重要）
    age_hours = (datetime.now() - memory.timestamp).total_seconds() / 3600
    score += max(0, 1 - age_hours / 720)  # 30天内衰减

    # 访问频率
    score += min(0.3, memory.access_count * 0.05)

    # 显式标记
    if memory.flags.important:
        score += 0.3

    # 情感强度
    score += memory.sentiment * 0.2

    return min(1.0, score)
```

**记忆压缩：**
```python
def compress_memories(memories):
    """压缩多条相关记忆为摘要"""
    summary = llm.generate(f"""
    请将以下记忆压缩为简洁摘要：
    {chr(10).join(m.content for m in memories)}
    """)
    return Memory(content=summary, compressed=True)
```

## 5. 规划与推理

### 5.1 思维链（Chain of Thought）

**基本CoT：**
```
问题: 市场有苹果和橙子，苹果3元，橙子5元，
     买3个苹果和2个橙子需要多少钱？

思考过程:
1. 计算苹果费用: 3 × 3 = 9元
2. 计算橙子费用: 2 × 5 = 10元
3. 总费用: 9 + 10 = 19元

答案: 19元
```

**实现：**
```python
def chain_of_thought(problem):
    prompt = f"""
    请一步步思考以下问题，最后给出答案。

    问题: {problem}

    思考过程:
    """

    response = llm.generate(
        prompt,
        temperature=0.0  # 确定性输出
    )

    # 解析答案
    answer = extract_final_answer(response)
    return answer, response
```

### 5.2 自我一致性（Self-Consistency）

```python
def self_consistent_solve(problem, n_samples=5):
    """生成多个推理路径，选择最一致的答案"""
    answers = []

    for _ in range(n_samples):
        # 生成推理路径
        response = llm.generate(
            f"问题: {problem}\n思考过程:",
            temperature=0.7  # 允许多样性
        )
        answer = extract_answer(response)
        answers.append(answer)

    # 投票选择
    from collections import Counter
    most_common = Counter(answers).most_common(1)[0][0]

    return most_common, answers
```

### 5.3 树搜索（Tree of Thoughts）

```
问题初始状态
    ├── 思考1a → 状态1a
    │   ├── 思考2a → 状态2a
    │   └── 思考2b → 状态2b
    │
    ├── 思考1b → 状态1b
    │   └── 思考2c → 状态2c
    │
    └── 思考1c → 状态1c
        ├── 思考2d → 状态2d ✅ (最优)
        └── 思考2e → 状态2e
```

**实现框架：**
```python
class TreeOfThoughts:
    def __init__(self, max_depth=3, branches=3):
        self.max_depth = max_depth
        self.branches = branches

    def solve(self, initial_state):
        root = Node(state=initial_state)

        for depth in range(self.max_depth):
            # 为每个节点生成候选思考
            leaves = self.get_leaves(root, depth)

            for leaf in leaves:
                thoughts = self.generate_thoughts(
                    leaf.state,
                    n=self.branches
                )

                for thought in thoughts:
                    new_state = self.apply_thought(leaf.state, thought)
                    score = self.evaluate(new_state)

                    leaf.add_child(
                        state=new_state,
                        thought=thought,
                        score=score
                    )

        # 返回最优路径
        return self.get_best_path(root)
```

### 5.4 反思机制（Reflection）

```
行动 → 观察 → 反思 → 调整 → 行动
```

**实现：**
```python
def reflect_and_adjust(action, observation, goal):
    """反思行动结果并调整策略"""
    reflection = llm.generate(f"""
    目标: {goal}
    已采取的行动: {action}
    观察到的结果: {observation}

    请反思:
    1. 行动是否有效？
    2. 什么做得好？什么需要改进？
    3. 下一步应该如何调整？

    反思:
    """)

    adjustment = llm.generate(f"""
    基于以下反思，请提出具体的调整方案:
    {reflection}

    调整方案:
    """)

    return adjustment
```

## 6. Agent框架对比

### 6.1 LangChain Agent

```python
from langchain.agents import create_openai_functions_agent
from langchain.tools import Tool
from langchain_openai import ChatOpenAI

# 定义工具
tools = [
    Tool(
        name="Search",
        func=search_func,
        description="搜索互联网信息"
    ),
    Tool(
        name="Calculator",
        func=calculator,
        description="执行数学计算"
    )
]

# 创建Agent
llm = ChatOpenAI(model="gpt-4")
agent = create_openai_functions_agent(llm, tools, prompt)

# 执行
result = agent.invoke({"input": "苹果和橙子哪个更贵？"})
```

**特点：**
- ✅ 工具丰富
- ✅ 文档完善
- ❌ 抽象层次高，定制性有限

### 6.2 AutoGen

```python
import autogen

# 定义Agent
assistant = autogen.AssistantAgent(
    name="assistant",
    llm_config={"model": "gpt-4"}
)

user_proxy = autogen.UserProxyAgent(
    name="user",
    human_input_mode="NEVER",
    code_execution_config={"work_dir": "coding"}
)

# 对话
user_proxy.initiate_chat(
    assistant,
    message="写一个Python函数计算斐波那契数列"
)
```

**特点：**
- ✅ 多Agent对话一流
- ✅ 代码执行内置
- ✅ 可扩展性强
- ❌ 学习曲线陡

### 6.3 CrewAI

```python
from crewai import Agent, Task, Crew

# 定义Agent
researcher = Agent(
    role="研究员",
    goal="收集最新技术信息",
    backstory="你是一位经验丰富的技术研究员",
    tools=[search_tool]
)

writer = Agent(
    role="作家",
    goal="撰写技术文章",
    backstory="你擅长将复杂技术讲得通俗易懂"
)

# 定义任务
research_task = Task(
    description="研究LLM的最新进展",
    agent=researcher
)

write_task = Task(
    description="基于研究结果撰写文章",
    agent=writer
)

# 组装团队
crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, write_task]
)

# 执行
result = crew.kickoff()
```

**特点：**
- ✅ 角色定义清晰
- ✅ 工作流直观
- ✅ 适合协作场景
- ❌ 相对较新

### 6.4 自建Agent框架

**核心模块：**
```python
class SimpleAgent:
    def __init__(self, name, tools, llm):
        self.name = name
        self.tools = {t.name: t for t in tools}
        self.llm = llm
        self.memory = MemoryStore()
        self.planner = Planner(llm)

    def run(self, task):
        # 1. 规划
        plan = self.planner.make_plan(task)

        # 2. 执行
        results = []
        for step in plan.steps:
            # 检索相关记忆
            context = self.memory.recall(step.description)

            # 选择工具
            tool = self.select_tool(step, context)

            # 执行
            result = tool.execute(step.params)
            results.append(result)

            # 保存记忆
            self.memory.add(result)

        # 3. 总结
        return self.summarize(results)
```

## 7. Agent评估

### 7.1 评估维度

| 维度 | 指标 | 测量方法 |
|------|------|----------|
| 任务完成 | 成功率、完成时间 | 单元测试、端到端测试 |
| 效率 | Token消耗、API调用数 | 日志分析 |
| 可靠性 | 失败率、恢复能力 | 异常测试 |
| 安全性 | 提示注入、数据泄露 | 安全测试 |
| 用户体验 | 满意度、易用性 | 用户反馈 |

### 7.2 评估框架

```python
class AgentEvaluator:
    def __init__(self, agent, test_cases):
        self.agent = agent
        self.test_cases = test_cases

    def evaluate(self):
        results = []

        for case in self.test_cases:
            start_time = time.time()

            try:
                output = self.agent.run(case.input)

                result = {
                    "case_id": case.id,
                    "success": self.check_success(output, case.expected),
                    "output": output,
                    "tokens": self.agent.token_usage,
                    "duration": time.time() - start_time,
                    "error": None
                }
            except Exception as e:
                result = {
                    "case_id": case.id,
                    "success": False,
                    "error": str(e)
                }

            results.append(result)

        return self.generate_report(results)
```

## 8. 最佳实践

### 8.1 设计原则

- **单一职责**：每个Agent专注一个领域
- **工具优先**：优先使用工具而非生成答案
- **记忆管理**：及时归档和清理记忆
- **错误处理**：优雅降级和重试机制
- **可观测性**：记录决策过程

### 8.2 常见陷阱

| 陷阱 | 说明 | 解决方案 |
|------|------|----------|
| 无限循环 | Agent陷入重复行动 | 设置最大步数、检测循环 |
| 幻觉工具 | 调用不存在的工具 | 严格验证工具名 |
- | 上下文溢出 | 记忆超过窗口 | 定期压缩、分块处理 |
| 过度规划 | 计划太详细难执行 | 迭代式规划 |
| 目标漂移 | 偏离原始目标 | 定期对齐目标 |

### 8.3 性能优化

```python
# 并行工具调用
async def parallel_tools_execution(tools_calls):
    tasks = [execute_tool(call) for call in tools_calls]
    return await asyncio.gather(*tasks)

# 缓存工具结果
@lru_cache(maxsize=1000)
def cached_tool(arg):
    return expensive_tool(arg)

# 流式输出
def streaming_agent():
    for chunk in llm.stream(prompt):
        if chunk.requires_tool:
            yield execute_tool(chunk.tool_call)
        else:
            yield chunk.content
```

---

**更新时间**: 2026-03-30
**相关文档**: 01-AI基础概念.md, 03-AI框架详解.md
