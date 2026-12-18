from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import time
from agent import agent

app = FastAPI(
    title="Fatloss AI Agent API",
    description="减脂期饮食与运动管理 AI Agent 后端接口",
    version="1.0.0"
)

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]

class ChatResponse(BaseModel):
    reply: str
    called_tools: List[str]
    elapsed_sec: float

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if not req.messages:
        raise HTTPException(status_code=400, detail="messages 不能为空")

    t0 = time.time()
    try:
        # 转成 LangChain 需要的 dict 格式
        lc_messages = [{"role": m.role, "content": m.content} for m in req.messages]
        result = agent.invoke({"messages": lc_messages})

        msgs = result["messages"]
        reply = msgs[-1].content if msgs else ""

        # 提取本轮调用的工具名
        called_tools = []
        for msg in msgs:
            tool_calls = getattr(msg, "tool_calls", None)
            if tool_calls:
                for tc in tool_calls:
                    name = tc.get("name") if isinstance(tc, dict) else getattr(tc, "name", None)
                    if name and name not in called_tools:
                        called_tools.append(name)

        return ChatResponse(
            reply=reply,
            called_tools=called_tools,
            elapsed_sec=round(time.time() - t0, 2)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent 处理失败: {str(e)}")