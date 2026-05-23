"""POST /api/chat (SSE 流式端点) - 兼容 Vercel AI SDK Data Stream Protocol"""

import json
from collections.abc import AsyncGenerator

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage

from agent_server.agent.graph import graph
from agent_server.models.schemas import ChatRequest

router = APIRouter()


async def _generate_stream(request: ChatRequest) -> AsyncGenerator[str, None]:
    """生成兼容 Vercel AI SDK Data Stream Protocol 的流式响应。

    输出格式: 0:"token_text"\n
    其中 token_text 是 JSON 编码的字符串内容。
    """
    # 将请求消息转换为 LangChain 消息格式
    messages = [
        HumanMessage(content=msg.content) if msg.role == "user" else
        {"role": msg.role, "content": msg.content}
        for msg in request.messages
    ]

    input_data = {"messages": messages}

    # 使用 astream_events 获取流式 token
    async for event in graph.astream_events(input_data, version="v2"):
        if event["event"] == "on_chat_model_stream":
            chunk = event["data"]["chunk"]
            if hasattr(chunk, "content") and chunk.content:
                # Vercel AI SDK Data Stream Protocol 格式:
                # 0:"token_text"\n
                token = json.dumps(chunk.content, ensure_ascii=False)
                yield f"0:{token}\n"


@router.post("/api/chat")
async def chat(raw_request: Request) -> StreamingResponse:
    """流式聊天端点，兼容 Vercel AI SDK Data Stream Protocol"""
    # 读取原始请求体
    body = await raw_request.json()
    
    # 转换 Vercel AI SDK 格式到 backend 格式
    # Vercel AI SDK 格式: { messages: [{ role, parts: [{ type, text }] }] }
    # Backend 格式: { messages: [{ role, content }] }
    transformed_messages = []
    for msg in body.get("messages", []):
        if "content" in msg:
            # 已经是 backend 格式
            transformed_messages.append(msg)
        elif "parts" in msg:
            # Vercel AI SDK 格式，提取文本内容
            text_content = ""
            for part in msg["parts"]:
                if part.get("type") == "text":
                    text_content = part.get("text", "")
                    break
            transformed_messages.append({
                "role": msg.get("role", "user"),
                "content": text_content
            })
    
    # 创建 ChatRequest
    request = ChatRequest(messages=transformed_messages)
    
    return StreamingResponse(
        _generate_stream(request),
        media_type="text/plain; charset=utf-8",
    )
