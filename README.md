# measured-agent

一个**从零手写**的 ReAct agent，重点不是"能跑"，而是**能说出它好到什么程度、坏在哪一轮**。

- 不用 LangChain / CrewAI 之类框架，也不用 OpenAI SDK：HTTP 用标准库 `urllib`，循环、工具协议、上下文裁剪全部自己写
- 有评测：20 道用例，每条多次采样，报两个数
- 有 trace：每次 `run_agent` 一行 JSONL，记下轮数、工具、耗时、token、**窗口裁掉几条**
- 有失败案例：记忆用例在窗口下 0/5，在无窗口下 5/5——同一个 agent，唯一变量是裁剪

## 30 秒跑起来

```powershell
$env:DEEPSEEK_API_KEY = "sk-..."     # 只用环境变量，不写进代码
python code/run_evals.py             # 工具选择：17 条 × 3 次
python code/memory_eval.py           # 记忆：3 条 × 5 次
python code/retrieve.py              # 检索：切块，不联网
```

前两条要花 token（约 51 + 150 次请求）。

## 当前数字

| 评测 | 用例 | 采样 | 单次通过率 | 多次全过 |
|---|---|---|---|---|
| 工具选择 | 17 | ×3 | **50/51 = 98%** | **16/17** |
| 记忆（`max_messages=10`） | 3 | ×5 | **10/15 = 67%** | **2/3** |

唯一失手的工具用例：`帮我写一首关于天气的诗` → 3 次里 1 次调了两个工具（看到"天气"就调）。

记忆的分界：近距离 5/5、中距离 5/5、**远距离 0/5**。远距离那 5 条回复里，"小明" 一次都没出现、"豆豆" 出现 3 次——被模型自己复述过的信息活了下来，只说一次的死了。

## 结构

```
code/
  real_llm.py      ask_real() + TOOLS_SCHEMA（DeepSeek，urllib）
  item02_tools.py  TOOLS / execute_tool_call / run_agent / trim_v2 / build_with_summary
  trace_logger.py  log(dict) -> trace.jsonl
  run_evals.py     工具选择评测（3 次采样，两个数）
  memory_eval.py   记忆评测（run_dialog，3 × 5）
  retrieve.py      关键词检索（D17：切块已完成，打分未写）
dirs/
  evals.json       17 条工具用例（expect_tool / expect_tools / forbid_tools）
  evals_memory.json 3 条记忆用例（setup / probe / must_contain）
corpus/            5 篇检索语料（见 corpus/README.md）
docs/              学习记录：PROGRESS / PITFALLS / MAP / notes
```

## 三个设计决定

1. **窗口用索引集合**：`protected | tail` 取并集再 `sorted()`——集合天然去重，排序天然保序；直接拼列表会出现重复和错序。
2. **trace 写在 `finally`**：`run_agent` 有四个 return 出口，放 `finally` 一处收口才不会漏。
3. **判据可组合**：`expect_tool`（单值）/ `expect_tools`（缺一不可）/ `forbid_tools`（一个都不许）；顺序无关。

## 已知限制

- 判据只看**工具名**，看不到参数和调用次数（「上海和北京哪个更冷」这类题会假绿）
- 记忆判据是**子串包含**，回答"你叫小明吧？"也算过
- 摘要函数 `build_with_summary` 写好了，但**没接进真链路**
- 没有测试、没有打包——这是下一步

## 路线图

1. 检索打分（bigram + idf + 长度归一化）
2. 上下文拆文件：`tools.py` / `context.py` / `loop.py`
3. 给纯函数写测试（`trim_v2` 三条验收）
4. `pyproject.toml` + 一条命令跑评测

## 语料

`corpus/` 里的 5 篇文档来自本地学习用的教材仓库，**仅用于本地实验**；公开发布前请替换成你有权分发的内容。见 `corpus/README.md`。
