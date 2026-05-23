"""Pydantic 请求/响应模型"""

from pydantic import BaseModel


class ChatMessage(BaseModel):
    """单条聊天消息"""
    role: str
    content: str


class ChatRequest(BaseModel):
    """聊天请求"""
    messages: list[ChatMessage]
    thread_id: str | None = None
