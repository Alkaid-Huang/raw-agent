# agent.md

本文件是本仓库的工作约定，写给 AI 助手看；人读同样成立。

它只写长期约定：流程、命名、禁止事项。具体的模块、接口、依赖选型由任务规格决定，不写在这里。

## 一、参考项目与归档

- `agent-from-scratch/` 是参考项目，只读。
- `_archive/` 是旧学习代码的归档，不参与构建。
- 其余目录都是本项目自己的代码。

## 二、项目

- **技术栈**：Python 3.12；不使用任何 agent 框架或模型 SDK。
- **依赖**：允许引入依赖，前提是它能明显减少自研代码，或提供标准库难以实现的能力。每个运行时依赖都必须在 `pyproject.toml` 中声明，并在引入时说明用途。
- **是什么**：一个从零手写的 ReAct agent。重点不是"能跑"，而是"能说出它好到什么程度、坏在哪一轮"——带评测（eval）与运行记录（trace）。
- **语言**：与用户交流用中文；代码标识符用英文，注释与文档用中文。
- **沟通**：直接给结论。不写"你说得对""完全正确"这类附和开场；有不同意见直接说，并给出理由。

## 三、命名

遵循 PEP 8：类用 `PascalCase`，函数、方法、变量用 `snake_case`，常量用 `UPPER_SNAKE_CASE`，模块用小写单词。

**宁长勿短，不滥用缩写**：

| 用 | 不用 |
|---|---|
| `execute_tool_call` | `exec_tc` |
| `trim_messages` | `trim` |
| `build_system_prompt` | `bsp` |
| `parse_model_response` | `parse_resp` |

公认缩写除外：`llm`、`api`、`url`、`id`、`json`、`http`。

私有实现加前导下划线（`_parse_response`）；跨模块只经由包的公开导出访问。

## 四、仓库结构

```text
raw-agent/
├─ src/raw_agent/          # 包本体
│  ├─ __init__.py          # 版本号与公开导出
│  ├─ agent.py             # ReAct 主循环
│  ├─ llm/                 # 模型调用与响应解析
│  └─ tools/               # 工具协议、注册表、执行
├─ tests/                  # pytest 单元与集成测试
├─ docs/                   # 项目文档（待建）
├─ data/                   # 评测用例与语料（待建）
├─ .github/workflows/      # ci.yml（门禁）、release.yml（发布）
├─ pyproject.toml          # 依赖、ruff、mypy、ty、pytest、coverage
├─ uv.lock                 # 锁文件，必须提交
├─ _archive/               # 旧学习代码归档，忽略
└─ agent-from-scratch/     # 参考项目，只读，不进仓库
```

## 五、开发原则

1. **设计权在用户，执行权在助手。** 模块、函数、接口形状、伪代码由用户给出；助手只负责实现。
2. **信息量不足的指令不执行。** 例如"把 tool 模块实现"——没有接口、没有行为、没有验收，一律退回，要求补齐。
3. **每个任务至少包含五项**，缺项就问，不猜：

   ```text
   目标文件：src/raw_agent/tools.py
   函数签名：def execute_tool_call(call: dict) -> str
   输入输出：输入 OpenAI tool_call 字典；返回执行结果的 JSON 字符串
   行为/伪代码：解析参数 → 查注册表 → 执行 → 异常转字符串
   验收：uv run pytest tests/test_tools.py -q 全绿
   ```

4. **接口有歧义时先复述确认；无歧义直接实现。**
5. **发现问题可以纠正**：先说清问题与替代方案，用户确认后按新方案执行，并记入 `docs/mark/`。
6. **每次改动收口前跑门禁**：

   ```powershell
   uv run ruff check .
   uv run ruff format --check .
   uv run mypy
   uv run ty check src
   uv run pytest
   ```

## 六、禁止事项

1. 禁止修改 `agent-from-scratch/` 下的任何文件。
2. 禁止引入 `pyproject.toml` 未声明的第三方依赖。需要新依赖时先提出，由用户批准后再写入 `pyproject.toml`。
3. 禁止在未运行门禁的情况下声称"已完成"；没验证过的只能写成"未验证"。
4. 禁止顺手重构任务范围之外的代码。
5. 禁止把 `_archive/` 或 `.venv` 纳入构建、测试或打包范围。

## 七、纠正记录

用户方案有问题、助手提出替代方案时，记录到 `docs/mark/`：

- 文件名：`YYYY-MM-DD-主题.md`
- 内容：原方案 / 发现的问题 / 替代方案 / 是否采纳
- 只记设计层面的纠正，不记语法笔误
