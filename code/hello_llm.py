#!/usr/bin/env python3
"""第一次跑通 LLM 接口：把模型返回的原始 JSON 打印出来。

要跑两次（见 learn/MAP.md 第四节）：

  第 1 次  模型"听话"——content 是一段装着 JSON 的**字符串**
    python tools\\fake_openai_server.py --port 8008 --scenario valid

  第 2 次  模型"不听话"——content 是一句普通中文，根本不是 JSON
    python tools\\fake_openai_server.py --port 8008

两次都在 D:\\01_Work\\01_Repo\\D-sakiko\\D_sakiko 下启动服务器，然后用
    python D:\\01_Work\\01_Repo\\D-sakiko\\learn\\code\\hello_llm.py
跑本文件。
"""

from __future__ import annotations

import json
import urllib.request
from datetime import datetime

URL = "http://127.0.0.1:8008/v1/chat/completions"

EMOTIONS = ['happiness' , 'sadness' , 'anger' , 'surprise' , 'fear' , 'disgust' , 'like']
def ask(text: str) -> dict:
    """发一条消息，返回服务端的完整 JSON。"""
    body = json.dumps(
        {
            "model": "demo",
            "messages": [{"role": "system", "content": build_contract(EMOTIONS)},
                {"role": "user", "content": text}],
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        URL,
        data=body,
        headers={"Content-Type": "application/json"},
    )
    payload = {
        "model": "demo",
        "messages": [{"role": "system", "content": build_contract(EMOTIONS)},
            {"role": "user", "content": text}],
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def split_segments(content: str) -> list[str]:
    """把模型返回的 content 拆成一句一句。

    TODO 1：先试着把 content 当 JSON 数组解析。
    
    TODO 2：如果它根本不是 JSON / 解析失败，你打算怎么办？
            提示：整段当一句？按句号切？直接报错？——这个决定没有标准答案。
    TODO 3：返回 list[str]，每项一句台词。
    """
    content = _strip_fence(content)  # 去掉模型有时裹在外面的 ``` 代码块，只留里面的内容。
    try:
        data = json.loads(content)          # ← 接住
        return [item["text"] for item in data]   # ← 从结果里取，不返回原串
    except json.JSONDecodeError:
        return [content]

def _strip_fence(content: str) -> str:
    """去掉模型有时裹在外面的 ``` 代码块，只留里面的内容。"""
    # 1. 先去首尾空白
    content = content.strip()
    # 2. 如果以 ``` 开头 → 砍掉前 3 个字符
    if content.startswith("```"):
        content = content[3:]
    # 3. 如果接着是 json → 砍掉 4 个字符
    if content.startswith("json"):
        content = content[4:]
    # 4. 再去一次首尾空白（去掉换行）
    content = content.strip()
    # 5. 如果以 ``` 结尾 → 砍掉后 3 个字符
    if content.endswith("```"):
        content = content[:-3]
    # 6. 返回
    content = content.strip()
    return content

def main() -> None:
    # 第一步：先把原始返回打印出来。这本身就已经是今天的作业。
    raw = ask("你好")
    # print("=== 原始返回（原始 JSON，不要美化）===")
    # print(json.dumps(raw, ensure_ascii=False, indent=2))
    content = raw["choices"][0]["message"]["content"]
    # print("类型:", type(content))
    # print("长度:", len(content))
    # print("前 20 个字符:", content[:20])
    # 第二步：等 split_segments 写完，再打开下面这段。
    # content = raw["choices"][0]["message"]["content"]
    #for i, seg in enumerate(split_segments(content), 1):
        #print(f"{i}. {seg}")
    # tests = [
    # '[{"text":"你好。"}]',                        # 本来就没裹
    # '```json\n[{"text":"你好。"}]\n```',          # 裹了 json
    # '```\n[{"text":"你好。"}]\n```',     # 不像 JSON
    # ]
    # for t in tests:
    #     print(repr(_strip_fence(t)))
    for i, seg in enumerate(split_segments(content), 1):
        print(f"{i}. {seg}")
    # contract = build_contract(EMOTIONS)
    # print("=== 我发给模型的契约 ===")
    # print(contract)
    # print("=== 结束 ===")
    print(json.dumps(TOOL_SCHEMA, ensure_ascii=False, indent=2))


def build_contract(emotions: list[str]) -> str:
    """生成本轮的输出契约，塞进 system 消息。"""
    # 要求：
    # 1. 只输出 JSON 数组，不要 Markdown
    fields = ['text' , 'emotion']
    example = {"text": "我明白了。", "emotion": "like"}
    line = "只要输出json数组，不要markdown,能用的字段有:"+'、'.join(fields)+"能用的情绪有："+'/'.join(emotions)+"，每个元素是一句台词，字段 text 必填、emotion 必填，emotion 只能是能用的那几个，示例:"+json.dumps([example], ensure_ascii=False) 
    # 2. 每个元素是一句台词，字段 text 必填、emotion 必填
    # 3. emotion 只能是传入的那几个，用 " / " 连起来
    # 4. 附一个示例（用 json.dumps 拼，别手写字符串）
    return line

from datetime import datetime

def get_time() -> dict:
    now = datetime.now()
    return {"time": now.strftime("%Y-%m-%d %H:%M:%S")}

TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_time",
        "description": "当用户询问现在几点、今天几号、今天星期几，或需要当前准确时间时调用。返回本地时间字符串。",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
}



if __name__ == "__main__":
    main()
