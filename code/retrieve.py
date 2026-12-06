"""
最小检索 · 第 1 步：只做"读进来 + 切块"，不打分。
块 = 检索单元，必须带出处（file），否则 top3 没法说"来自哪篇"。
"""
import re
from pathlib import Path

CORPUS = Path(__file__).resolve().parent.parent / "corpus"

DOCS = [
    CORPUS / "0022-use-authoritative-worldbook-packages-and-a-derived-index.md",
    CORPUS / "0025-layer-user-state-over-read-only-worldbook-packages.md",
    CORPUS / "0034-deliver-worldbook-knowledge-through-direct-context-and-hidden-tools.md",
    CORPUS / "0039-replace-global-lore-scope-with-package-scope.md",
    CORPUS / "worldbook-implementation-plan.md",
]

MAX_LEN = 200


def load_segments(path: str) -> list[dict]:
    """把一个文件切成块，每块 = {"file": 文件名, "text": 块文本}。"""
    text = Path(path).read_text(encoding="utf-8")
    name = Path(path).name
    segments = []

    for para in text.split("\n\n"):          # 按空行切
        para = para.strip()
        if not para:
            continue
        if len(para) <= MAX_LEN:
            pieces = [para]
        else:                                 # 太长 → 按句号切，句号留在前一句末尾
            pieces = [s.strip() for s in re.split(r"(?<=。)", para) if s.strip()]
        for p in pieces:
            segments.append({"file": name, "text": p})

    return segments


if __name__ == "__main__":
    total = 0
    for path in DOCS:
        segs = load_segments(path)
        total += len(segs)
        print(f"{Path(path).name}: {len(segs)} 块")
        if segs:
            print(f"    首块前 60 字: {segs[0]['text'][:60]}")
    print(f"\n总块数: {total}")
