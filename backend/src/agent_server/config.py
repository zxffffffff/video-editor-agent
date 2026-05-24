"""环境变量配置加载"""

import os
from dotenv import load_dotenv

load_dotenv()

# Simple LLM (本地小模型，用于简单任务和默认流程)
SIMPLE_LLM_API_KEY: str = os.getenv("SIMPLE_LLM_API_KEY", "")
SIMPLE_LLM_BASE_URL: str = os.getenv("SIMPLE_LLM_BASE_URL", "http://localhost:10101/v1")
SIMPLE_LLM_MODEL: str = os.getenv("SIMPLE_LLM_MODEL", "")

# Complex LLM (云端大模型，用于复杂任务和兜底重试)
COMPLEX_LLM_API_KEY: str = os.getenv("COMPLEX_LLM_API_KEY", "")
COMPLEX_LLM_BASE_URL: str = os.getenv("COMPLEX_LLM_BASE_URL", "https://api.openai.com/v1")
COMPLEX_LLM_MODEL: str = os.getenv("COMPLEX_LLM_MODEL", "gpt-4o")

# FireRed-OpenStoryline MCP 配置
STORYLINE_MCP_URL: str = os.getenv("STORYLINE_MCP_URL", "http://localhost:8001/mcp")
STORYLINE_SESSION_ID: str = os.getenv("STORYLINE_SESSION_ID", "video_editor_agent_001")
