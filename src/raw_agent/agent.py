"""
Agent核心
"""
import json

#
def run(messages: list, max_rounds: int = 10, max_messages: int | None = 10) -> str:
    
    

    while max_rounds > 0:
        #response = ask_real(messages, tools=TOOLS_SCHEMA)
        # view = messages if max_messages is None else trim_v2(messages, max_messages)
        view = messages if max_messages is None else trim_v2(messages, max_messages)
        sent = len(view)
        dropped = len(messages) - len(view)
 
        response = ask_real(view, tools=TOOLS_SCHEMA)
        message = response['choices'][0]['message']
        global token_usage
        token_usage += response.get('usage', {}).get('total_tokens', 0)
        tokens += response.get('usage', {}).get('total_tokens', 0)
        rounds += 1
        #模型不回复，回空字符串
        if not response:
            return ''
            
        #添加上下文到messages
        messages.append(message)

            #如果工具为空，向上下文中添加工具为空错误，然后交过llm，从llm的回复中提取content返回，这里先回空字符串
        if not TOOLS:
            return ''
            
        #如果工具不为空，提取tool_calls，执行工具调用，并将结果添加到上下文中，然后交给llm，从llm的回复中提取content返回
        tool_calls = message.get('tool_calls')

        #如果模型不需要调用模型了，回复内容
        if not tool_calls:
                return message.get('content', '')
        tools.append([c['function']['name'] for c in tool_calls])
        for call in tool_calls:    
            result = execute_tool_call(call)
            #工具执行结果添加到上下文中
            messages.append({
                'role': 'tool',
                'tool_call_id': call['id'],
                'content': result
                })

        max_rounds -= 1

        return '达到工具执行上限，已经停止了'

#一个思考-行动回合，先思考，再行动。中间转换接口和维护上下文
def _step():
    pass

#思考部分传入上下文，调用真模型，返回上下文
def _think():
    pass

#行动部分传入调用工具列表，执行工具，返回调用结果
def _act():
    pass