"""
trace：一次 run_agent 调用追加一行 JSONL。
一行一个 JSON，记事本能看，python 一行行读。
"""
import json
from datetime import datetime
from pathlib import Path

TRACE_PATH = Path(__file__).parent / "trace.jsonl"


def log(record: dict) -> None:
    record = {"ts": datetime.now().isoformat(timespec="seconds"), **record}
    with open(TRACE_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
