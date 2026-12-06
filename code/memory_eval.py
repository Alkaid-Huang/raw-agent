"""
记忆评测：3 条用例，每条 5 次，固定窗口 max_messages=10。
判据：最后一轮回复里必须包含 must_contain 的全部关键词。
报两个数：单次通过率 + 5 次全过的条数。
"""
import json
from pathlib import Path

from item02_tools import run_agent


def run_dialog(turns: list[str], max_messages: int | None = 10) -> str:
    """按顺序跑完多轮，返回最后一轮回复。"""
    messages = [{"role": "system", "content": "你是助手。"}]
    reply = ""
    for turn in turns:
        messages.append({"role": "user", "content": turn})
        reply = run_agent(messages, max_messages=max_messages)
    return reply


CASES = json.loads((Path(__file__).parent / "evals_memory.json").read_text(encoding="utf-8"))
RUNS = 5
MAX_MESSAGES = 10

total_ok = 0
all_pass = 0
for case in CASES:
    oks = []
    for i in range(RUNS):
        reply = run_dialog(case["setup"] + [case["probe"]], max_messages=MAX_MESSAGES)
        ok = all(k in reply for k in case["must_contain"])
        oks.append(ok)
        print(f"  [{case['id']}] 第 {i+1} 次: {'✅' if ok else '❌'}")
        if not ok:
            print(f"     实际回复: {reply!r}")
    total_ok += sum(oks)
    all_pass += 1 if all(oks) else 0
    print(f"  → [{case['id']}] {case['note']}: {sum(oks)}/{RUNS}\n")

total = len(CASES) * RUNS
print(f"单次通过率: {total_ok}/{total} = {total_ok / total:.0%}")
print(f"{RUNS} 次全过: {all_pass}/{len(CASES)} 条")
