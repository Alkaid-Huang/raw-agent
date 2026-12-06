# 第 1 周

- 做了什么：调通假 LLM 服务器，写出 split_segments 两层降级（JSON 取 text / 非 JSON 整段兜底），返回 list[str]。
- 卡在哪：split_segments 返回了原字符串而不是解析结果，而且程序不报错，我没发现。
- 怎么出来的：助手指出 json.loads 的结果没被接住，我自己对回去改的。