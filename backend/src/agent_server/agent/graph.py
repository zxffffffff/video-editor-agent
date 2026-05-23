"""LangGraph StateGraph 定义"""

from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import MessagesState

from agent_server.config import (
    SIMPLE_LLM_API_KEY, SIMPLE_LLM_BASE_URL, SIMPLE_LLM_MODEL,
    COMPLEX_LLM_API_KEY, COMPLEX_LLM_BASE_URL, COMPLEX_LLM_MODEL,
)


def _get_simple_llm() -> ChatOpenAI | None:
    """获取简单任务 LLM 实例（可能为空）"""
    if not SIMPLE_LLM_API_KEY:
        return None
    return ChatOpenAI(
        model=SIMPLE_LLM_MODEL,
        api_key=SIMPLE_LLM_API_KEY,
        base_url=SIMPLE_LLM_BASE_URL,
        streaming=True,
    )


def _get_complex_llm() -> ChatOpenAI | None:
    """获取复杂任务 LLM 实例（可能为空）"""
    if not COMPLEX_LLM_API_KEY:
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
            # 如果复杂 LLM 未配置，降级使用简单 LLM
            llm = _get_simple_llm()
            if llm is None:
                raise ValueError("No LLM configured. Please set COMPLEX_LLM_API_KEY or SIMPLE_LLM_API_KEY")
        return llm
    else:
        llm = _get_simple_llm()
        if llm is None:
            # 如果简单 LLM 未配置，尝试使用复杂 LLM
            llm = _get_complex_llm()
            if llm is None:
                raise ValueError("No LLM configured. Please set SIMPLE_LLM_API_KEY or COMPLEX_LLM_API_KEY")
        return llm


async def call_model(state: MessagesState) -> dict:
    """调用 LLM 生成回复（默认使用简单 LLM）"""
    llm = _get_llm(use_complex=False)
    response = await llm.ainvoke(state["messages"])
    return {"messages": [response]}


async def call_model_complex(state: MessagesState) -> dict:
    """调用复杂 LLM 生成回复（用于复杂任务或兜底）"""
    llm = _get_llm(use_complex=True)
    response = await llm.ainvoke(state["messages"])
    return {"messages": [response]}


# 构建 StateGraph
builder = StateGraph(MessagesState)

# 添加节点
builder.add_node("call_model", call_model)
builder.add_node("call_model_complex", call_model_complex)

# 定义边（默认使用简单 LLM）
builder.add_edge(START, "call_model")
builder.add_edge("call_model", END)

# TODO: 后续在此处接入 tools 节点和复杂任务路由
# builder.add_node("tools", tool_node)
# builder.add_conditional_edges("call_model", should_continue, {
#     "tools": "tools", 
#     "complex": "call_model_complex",
#     END: END
# })
# builder.add_edge("tools", "call_model")
# builder.add_edge("call_model_complex", END)

# 编译 graph
graph = builder.compile()
