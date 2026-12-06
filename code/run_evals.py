"""
这个文件是跑测评的（工具选择类）
两种用例写法并存：
  - 老写法 expect_tool: "x" 或 None（None = 一个都不许调）
  - 新写法 expect_tools: [...]（必须全出现）+ forbid_tools: [...]（一个都不许出现）
每条跑 3 次，报两个数：单次通过率 + 3 次全过的条数。
"""
import json
from pathlib import Path

from real_llm import ask_real, TOOLS_SCHEMA

CASES = json.loads((Path(__file__).parent / "evals.json").read_text(encoding="utf-8"))
RUNS = 3


def got_tools(case: dict) -> list[str]:
    """跑一条 case，返回它实际调用的所有工具名；没调返回空列表。"""
    raw = ask_real(
        [{"role": "user", "content": case["input"]}],
        tools=TOOLS_SCHEMA,
    )
    msg = raw["choices"][0]["message"]
    calls = msg.get("tool_calls") or []          # 真模型没工具时是 None
    return [c["function"]["name"] for c in calls]


def is_ok(case: dict, got: list[str]) -> bool:
    """判据集中在这一处，改判据只改这里。"""
    if "expect_tools" in case:
        must = case["expect_tools"] or []
        forbid = case.get("forbid_tools") or []
        return all(t in got for t in must) and not any(t in got for t in forbid)
    if case["expect_tool"] is None:              # 老写法：负例，一个都不许调
        return not got
    return case["expect_tool"] in got            # 老写法：顺序无关


def expect_text(case: dict) -> str:
    """只给打印用，把期望说清楚。"""
    if "expect_tools" in case:
        must = "+".join(case["expect_tools"]) or "无"
        forbid = case.get("forbid_tools") or []
        return f"{must}（禁 {'/'.join(forbid)}）" if forbid else must
    return str(case["expect_tool"])


total_ok = 0
all_pass = 0
for case in CASES:
    oks = []
    for i in range(RUNS):
        got = got_tools(case)
        ok = is_ok(case, got)
        oks.append(ok)
        print(f"  [{'✅' if ok else '❌'}] [{case['id']}] 第 {i+1} 次  期望 {expect_text(case)} / 实际 {got}")
    total_ok += sum(oks)
    all_pass += 1 if all(oks) else 0
    print(f"  [{case['id']}] {case['input']}  →  {sum(oks)}/{RUNS}\n")

total = len(CASES) * RUNS
print(f"单次通过率: {total_ok}/{total} = {total_ok / total:.0%}")
print(f"3 次全过: {all_pass}/{len(CASES)} 条")
