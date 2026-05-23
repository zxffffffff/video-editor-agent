"""LLM 路由逻辑 - 根据任务复杂度选择 LLM"""

from typing import Literal


def estimate_complexity(messages: list[dict]) -> Literal["simple", "complex"]:
    """
    估算消息复杂度，决定使用哪个 LLM
    
    Args:
        messages: 对话历史消息列表
        
    Returns:
        "simple" 或 "complex"
    """
    # 简单启发式规则（可根据实际需求调整）
    
    # 规则 1：消息长度超过阈值
    total_length = sum(len(msg.get("content", "")) for msg in messages)
    if total_length > 2000:
        return "complex"
    
    # 规则 2：包含特定关键词
    complex_keywords = ["分析", "总结", "规划", "设计", "优化", "compare", "analyze"]
    last_message = messages[-1].get("content", "").lower() if messages else ""
    if any(keyword in last_message for keyword in complex_keywords):
        return "complex"
    
    # 规则 3：多轮对话（超过 5 轮）
    if len(messages) > 10:
        return "complex"
    
    return "simple"


def should_retry_with_complex(error: Exception, retry_count: int) -> bool:
    """
    判断是否应该用复杂 LLM 重试
    
    Args:
        error: 捕获的异常
        retry_count: 已重试次数
        
    Returns:
        True 表示应该用复杂 LLM 重试
    """
    # 最多重试 1 次
    if retry_count >= 1:
        return False
    
    # JSON 解析错误、格式错误等
    error_msg = str(error).lower()
    if any(keyword in error_msg for keyword in [
        "json", "parse", "format", "schema", "validation"
    ]):
        return True
    
    # 其他错误不重试
    return False
