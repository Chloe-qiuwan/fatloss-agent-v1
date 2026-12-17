from agent import agent

messages = []

def chat(user_input):
    print(f"\n👤 用户: {user_input}")
    messages.append({"role": "user", "content": user_input})
    result = agent.invoke({"messages": messages})
    messages.extend(result["messages"][len(messages):])
    print(f"🤖 Agent: {result['messages'][-1].content}")

chat("中午吃了碗牛肉面，帮我记午餐")
chat("记错了，牛肉面应该是550大卡，帮我改一下")
chat("今天吃了什么")