"""
跑一个真实模型，和 fake_llm.py 对比。
1. 先在命令行里设置环境变量 DEEPSEEK_API_KEY = "sk-你新生成的那个"
2. 然后在命令行里跑本文件，看看输出。
"""
import json
import os
import urllib.request

#阶段一，跑一个真实模型============================================================
#1.从环境变量读key，$env:DEEPSEEK_API_KEY = "sk-你新生成的那个"
API_KEY = os.environ.get("DEEPSEEK_API_KEY")
if not API_KEY:
    raise SystemExit("没设置 DEEPSEEK_API_KEY 环境变量")

URL = "https://api.deepseek.com/chat/completions"


def ask_real(messages: list, tools: list | None = None) -> dict:
    """调真实模型，返回完整 response（格式和你的 fake_llm 一样）。"""
    payload = {"model": "deepseek-flash", "messages": messages}
    if tools:
        payload["tools"] = tools
    body = json.dumps(payload).encode("utf-8")
    
    req = urllib.request.Request(
        URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))

#2.然后是让模型自己决定要不要调用工具========================================
TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "get_time",
            "description": "当用户询问现在几点、今天几号、今天星期几，或需要当前准确时间时调用。返回本地时间字符串。",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "当用户询问某地天气时调用。返回该城市当前天气。",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "城市名称，例如：上海"},
                },
                "required": ["city"],
            },
        },
    },
]

#测试=========================================
#第一次接真实模型测试i======================================
if __name__ == "__main__":
    raw = ask_real([{"role": "user", "content": "用一句话介绍你自己"}])
    print(json.dumps(raw, ensure_ascii=False, indent=2))

#2.test工具决定测试
# if __name__ == "__main__":
#     for q in ["现在几点了？", "你好呀", "上海天气怎么样？"]:
#         raw = ask_real([{"role": "user", "content": q}], tools=TOOLS_SCHEMA)
#         msg = raw["choices"][0]["message"]
#         print("问:", q)
#         print("  调工具:", msg.get("tool_calls"))
#         print("  直接说:", (msg.get("content") or "")[:40])
#         print("  用量:", raw.get("usage"))
#         print()