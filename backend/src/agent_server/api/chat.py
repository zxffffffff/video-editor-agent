"""POST /api/chat (SSE 流式端点) - 兼容 Vercel AI SDK Data Stream Protocol"""

import json
from collections.abc import AsyncGenerator

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage, BaseMessage

from agent_server.agent.graph import graph
from agent_server.models.schemas import ChatRequest

router = APIRouter()


def _message_to_dict(msg: BaseMessage) -> dict:
    """将 LangChain 消息转换为字典格式"""
    result = {
        "role": msg.type,
        "content": msg.content
    }
    
    if hasattr(msg, "tool_calls") and msg.tool_calls:
        result["tool_calls"] = msg.tool_calls
    if isinstance(msg, ToolMessage):
        result["tool_call_id"] = msg.tool_call_id
        result["name"] = msg.name
    
    return result


async def _generate_stream(request: ChatRequest) -> AsyncGenerator[str, None]:
    """生成兼容 Vercel AI SDK Data Stream Protocol 的流式响应。

    输出格式: 
      0:"token_text"\n              - 文本内容
      8:"tool_call_data"\n         - 工具调用
      9:"tool_result_data"\n       - 工具结果
    """
    # 将请求消息转换为 LangChain 消息格式
    messages = []
    for msg in request.messages:
        if msg.role == "user":
            messages.append(HumanMessage(content=msg.content))
        elif msg.role == "assistant":
            messages.append(AIMessage(content=msg.content))
        elif msg.role == "tool":
            # 处理工具消息（如果有）
            continue
        else:
            messages.append({"role": msg.role, "content": msg.content})

    input_data = {"messages": messages}
    final_message = None

    # 使用 astream_events 获取流式事件
    async for event in graph.astream_events(input_data, version="v2"):
        event_type = event["event"]
        event_name = event.get("name", "")
        
        if event_type == "on_chat_model_stream":
            # 文本 token 流式输出
            chunk = event["data"]["chunk"]
            if hasattr(chunk, "content") and chunk.content:
                token = json.dumps(chunk.content, ensure_ascii=False)
                yield f"0:{token}\n"
        
        elif event_type == "on_tool_start":
            # 工具开始调用
            tool_name = event_name
            tool_input = event["data"].get("input", {})
            data = {
                "name": tool_name,
                "input": tool_input
            }
            yield f"8:{json.dumps(data, ensure_ascii=False)}\n"
        
        elif event_type == "on_tool_end":
            # 工具调用完成
            tool_name = event_name
            tool_output = event["data"].get("output", {})
            data = {
                "name": tool_name,
                "output": tool_output
            }
            yield f"9:{json.dumps(data, ensure_ascii=False)}\n"
        
        elif event_type == "on_chain_end" and event_name == "LangGraph":
            # 链执行结束，获取最终状态
            output = event["data"].get("output", {})
            final_messages = output.get("messages", [])
            if final_messages:
                final_message = final_messages[-1]

    # 确保发送完成标记
    yield ""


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
