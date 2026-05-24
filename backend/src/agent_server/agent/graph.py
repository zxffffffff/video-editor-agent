"""LangGraph StateGraph 定义"""

import os
from typing import Annotated, Literal, TypedDict

import httpx
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langchain_core.tools import BaseTool
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import MessagesState, add_messages
from langgraph.prebuilt import ToolNode

from agent_server.config import (
    SIMPLE_LLM_API_KEY, SIMPLE_LLM_BASE_URL, SIMPLE_LLM_MODEL,
    COMPLEX_LLM_API_KEY, COMPLEX_LLM_BASE_URL, COMPLEX_LLM_MODEL,
)
from agent_server.mcp import get_storyline_tools


def _get_simple_llm() -> ChatOpenAI | None:
    """获取简单任务 LLM 实例（可能为空）"""
    # 本地 LLM 不需要 API Key，只需检查 base_url 和 model
    if not SIMPLE_LLM_BASE_URL or not SIMPLE_LLM_MODEL:
        return None
    
    # 临时禁用代理环境变量（避免 SOCKS 代理依赖问题）
    proxy_vars = ["http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY"]
    saved_env = {k: os.environ.pop(k, None) for k in proxy_vars}
    
    import logging
    logger = logging.getLogger(__name__)
    logger.info(f"Disabled proxies: {saved_env}")
    
    try:
        llm = ChatOpenAI(
            model=SIMPLE_LLM_MODEL,
            api_key=SIMPLE_LLM_API_KEY or "not-needed",
            base_url=SIMPLE_LLM_BASE_URL,
            streaming=True,
        )
        logger.info("LLM created successfully")
    except Exception as e:
        logger.error(f"Failed to create LLM: {e}")
        raise
    finally:
        # 恢复代理环境变量
        for k, v in saved_env.items():
            if v is not None:
                os.environ[k] = v
        logger.info(f"Restored proxies: {saved_env}")
    
    return llm


def _get_complex_llm() -> ChatOpenAI | None:
    """获取复杂任务 LLM 实例（可能为空）"""
    # 云端 LLM 需要 API Key
    if not COMPLEX_LLM_API_KEY or not COMPLEX_LLM_BASE_URL or not COMPLEX_LLM_MODEL:
        return None
    return ChatOpenAI(
        model=COMPLEX_LLM_MODEL,
        api_key=COMPLEX_LLM_API_KEY,
        base_url=COMPLEX_LLM_BASE_URL,
        streaming=True,
    )


def _get_llm(use_complex: bool = False) -> ChatOpenAI:
    """
    获取 LLM 实例
    
    Args:
        use_complex: True 使用复杂 LLM，False 使用简单 LLM
    
    Returns:
        ChatOpenAI 实例
        
    Raises:
        ValueError: 当请求的 LLM 未配置时
    """
    if use_complex:
        llm = _get_complex_llm()
        if llm is None:
            llm = _get_simple_llm()
            if llm is None:
                raise ValueError("No LLM configured. Please set COMPLEX_LLM_API_KEY or SIMPLE_LLM_API_KEY")
        return llm
    else:
        llm = _get_simple_llm()
        if llm is None:
            llm = _get_complex_llm()
            if llm is None:
                raise ValueError("No LLM configured. Please set SIMPLE_LLM_API_KEY or COMPLEX_LLM_API_KEY")
        return llm


# 获取 Storyline MCP 工具
try:
    storyline_tools = get_storyline_tools()
    print(f"Loaded {len(storyline_tools)} Storyline MCP tools")
except Exception as e:
    print(f"Warning: Could not load Storyline MCP tools: {e}")
    storyline_tools = []


class AgentState(TypedDict):
    """Agent 状态定义"""
    messages: Annotated[list[BaseMessage], add_messages]


def should_continue(state: AgentState) -> Literal["tools", END]:
    """
    决定是继续调用工具还是结束
    
    Args:
        state: 当前状态
        
    Returns:
        "tools" 表示需要调用工具，END 表示结束
    """
    messages = state["messages"]
    last_message = messages[-1]
    
    if last_message.tool_calls:
        return "tools"
    return END


async def call_model(state: AgentState) -> dict:
    """调用 LLM 生成回复（默认使用简单 LLM）"""
    llm = _get_llm(use_complex=False)
    
    # 临时禁用代理环境变量（避免 SOCKS 代理依赖问题）
    proxy_vars = ["http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY"]
    saved_env = {k: os.environ.pop(k, None) for k in proxy_vars}
    
    try:
        if storyline_tools:
            llm_with_tools = llm.bind_tools(storyline_tools)
            response = await llm_with_tools.ainvoke(state["messages"])
        else:
            response = await llm.ainvoke(state["messages"])
    finally:
        # 恢复代理环境变量
        for k, v in saved_env.items():
            if v is not None:
                os.environ[k] = v
    
    return {"messages": [response]}


async def call_model_complex(state: AgentState) -> dict:
    """调用复杂 LLM 生成回复（用于复杂任务）"""
    llm = _get_llm(use_complex=True)
    
    if storyline_tools:
        llm_with_tools = llm.bind_tools(storyline_tools)
        response = await llm_with_tools.ainvoke(state["messages"])
    else:
        response = await llm.ainvoke(state["messages"])
    
    return {"messages": [response]}


# 构建工具节点
tool_node = ToolNode(storyline_tools) if storyline_tools else None

# 构建 StateGraph
builder = StateGraph(AgentState)

# 添加节点
builder.add_node("call_model", call_model)
builder.add_node("call_model_complex", call_model_complex)
if tool_node:
    builder.add_node("tools", tool_node)

# 定义边
builder.add_edge(START, "call_model")

if tool_node:
    # 有工具时：使用条件边
    builder.add_conditional_edges(
        "call_model",
        should_continue,
        {
            "tools": "tools",
            END: END
        }
    )
    builder.add_edge("tools", "call_model")
else:
    # 无工具时：直接结束
    builder.add_edge("call_model", END)

# 编译 graph
graph = builder.compile()
