"""FireRed-OpenStoryline MCP 客户端"""

import logging
import uuid
from typing import List, Optional, Any, Dict, Type
from contextlib import asynccontextmanager

from langchain_core.tools import BaseTool
from langchain_core.callbacks import CallbackManagerForToolRun, AsyncCallbackManagerForToolRun
from pydantic import BaseModel, Field

from agent_server.config import STORYLINE_MCP_URL, STORYLINE_SESSION_ID

logger = logging.getLogger(__name__)


class StorylineMCPError(Exception):
    """Storyline MCP 客户端错误"""
    pass


# FireRed-OpenStoryline 工具列表
STORYLINE_TOOLS_INFO = [
    {
        "name": "load_media",
        "description": "加载和索引输入媒体文件。所有下游操作的入口点。",
        "input_args": {
            "inputs": List[Dict[str, Any]],
            "artifact_id": Optional[str],
            "lang": Optional[str],
        }
    },
    {
        "name": "search_media",
        "description": "在线搜索符合需求的媒体素材（图片、视频）。",
        "input_args": {
            "query": str,
            "count": Optional[int],
            "artifact_id": Optional[str],
            "lang": Optional[str],
        }
    },
    {
        "name": "split_shots",
        "description": "将视频分割为镜头片段。",
        "input_args": {
            "media": List[Dict[str, Any]],
            "artifact_id": Optional[str],
            "lang": Optional[str],
        }
    },
    {
        "name": "understand_clips",
        "description": "分析视频/图片内容，生成描述、情绪标签等。",
        "input_args": {
            "media": List[Dict[str, Any]],
            "artifact_id": Optional[str],
            "lang": Optional[str],
        }
    },
    {
        "name": "generate_script",
        "description": "根据主题和素材生成视频脚本。",
        "input_args": {
            "media": Optional[List[Dict[str, Any]]],
            "theme": Optional[str],
            "style": Optional[str],
            "artifact_id": Optional[str],
            "lang": Optional[str],
        }
    },
    {
        "name": "select_bgm",
        "description": "根据内容和情绪推荐背景音乐。",
        "input_args": {
            "script": Optional[Dict[str, Any]],
            "mood": Optional[str],
            "artifact_id": Optional[str],
            "lang": Optional[str],
        }
    },
    {
        "name": "plan_timeline",
        "description": "规划视频时间线，安排镜头顺序和时长。",
        "input_args": {
            "media": Optional[List[Dict[str, Any]]],
            "script": Optional[Dict[str, Any]],
            "bgm": Optional[Dict[str, Any]],
            "artifact_id": Optional[str],
            "lang": Optional[str],
        }
    },
    {
        "name": "plan_timeline_pro",
        "description": "高级时间线规划，支持更精细的控制。",
        "input_args": {
            "media": Optional[List[Dict[str, Any]]],
            "script": Optional[Dict[str, Any]],
            "bgm": Optional[Dict[str, Any]],
            "artifact_id": Optional[str],
            "lang": Optional[str],
        }
    },
    {
        "name": "render_video",
        "description": "渲染最终视频。",
        "input_args": {
            "timeline": Dict[str, Any],
            "artifact_id": Optional[str],
            "lang": Optional[str],
        }
    },
    {
        "name": "local_asr",
        "description": "对视频进行语音识别。",
        "input_args": {
            "media": List[Dict[str, Any]],
            "artifact_id": Optional[str],
            "lang": Optional[str],
        }
    },
    {
        "name": "speech_rough_cut",
        "description": "基于语音识别的口播视频粗剪。",
        "input_args": {
            "media": List[Dict[str, Any]],
            "asr_result": Optional[Dict[str, Any]],
            "artifact_id": Optional[str],
            "lang": Optional[str],
        }
    },
    {
        "name": "generate_ai_transition",
        "description": "生成 AI 转场镜头。",
        "input_args": {
            "from_clip": Dict[str, Any],
            "to_clip": Dict[str, Any],
            "description": Optional[str],
            "artifact_id": Optional[str],
            "lang": Optional[str],
        }
    },
    {
        "name": "read_node_history",
        "description": "通过 artifact_id 获取任何节点的执行结果。",
        "input_args": {
            "query_artifact_id": str,
            "artifact_id": Optional[str],
            "lang": Optional[str],
        }
    },
]


class StorylineBaseTool(BaseTool):
    """FireRed-OpenStoryline MCP 工具基类"""
    
    mcp_url: str = Field(default=STORYLINE_MCP_URL, description="MCP 服务器 URL")
    session_id: str = Field(default=STORYLINE_SESSION_ID, description="会话 ID")
    
    def _generate_artifact_id(self) -> str:
        """生成唯一的 artifact_id"""
        return f"tool_{uuid.uuid4().hex[:16]}"
    
    async def _call_storyline_api(
        self,
        tool_name: str,
        arguments: Dict[str, Any]
    ) -> Dict[str, Any]:
        """调用 Storyline MCP API"""
        import httpx
        
        artifact_id = arguments.get("artifact_id", self._generate_artifact_id())
        if "artifact_id" not in arguments:
            arguments["artifact_id"] = artifact_id
        
        if "lang" not in arguments:
            arguments["lang"] = "zh"
        
        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(
                    self.mcp_url,
                    headers={
                        "Content-Type": "application/json",
                        "X-Storyline-Session-Id": self.session_id,
                    },
                    json={
                        "jsonrpc": "2.0",
                        "id": str(uuid.uuid4()),
                        "method": "tools/call",
                        "params": {
                            "name": tool_name,
                            "arguments": arguments
                        }
                    }
                )
                response.raise_for_status()
                result = response.json()
                
                if "error" in result:
                    error_msg = str(result["error"])
                    logger.error(f"Storyline tool error: {error_msg}")
                    raise StorylineMCPError(f"Tool execution failed: {error_msg}")
                
                return result.get("result", {})
                
        except httpx.HTTPError as e:
            logger.error(f"HTTP error calling Storyline tool: {e}")
            raise StorylineMCPError(f"HTTP error: {e}")
        except Exception as e:
            logger.error(f"Error calling Storyline tool: {e}")
            raise StorylineMCPError(f"Error: {e}")
    
    def _run(
        self,
        *args: Any,
        **kwargs: Any
    ) -> Any:
        """同步运行（不推荐使用）"""
        raise NotImplementedError("This tool only supports async mode")


# 具体工具实现
class LoadMediaTool(StorylineBaseTool):
    """加载和索引媒体文件工具"""
    name: str = "storyline_load_media"
    description: str = "加载和索引输入媒体文件（图片、视频）。返回包含元数据的媒体列表。"
    
    async def _arun(
        self,
        inputs: List[Dict[str, Any]],
        artifact_id: Optional[str] = None,
        lang: str = "zh",
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
    ) -> Dict[str, Any]:
        args = {"inputs": inputs, "lang": lang}
        if artifact_id:
            args["artifact_id"] = artifact_id
        return await self._call_storyline_api("load_media", args)


class SearchMediaTool(StorylineBaseTool):
    """搜索在线媒体工具"""
    name: str = "storyline_search_media"
    description: str = "在线搜索符合需求的图片或视频素材。"
    
    async def _arun(
        self,
        query: str,
        count: int = 10,
        artifact_id: Optional[str] = None,
        lang: str = "zh",
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
    ) -> Dict[str, Any]:
        args = {"query": query, "count": count, "lang": lang}
        if artifact_id:
            args["artifact_id"] = artifact_id
        return await self._call_storyline_api("search_media", args)


class SplitShotsTool(StorylineBaseTool):
    """分割视频镜头工具"""
    name: str = "storyline_split_shots"
    description: str = "将视频分割为镜头片段，便于后续编辑。"
    
    async def _arun(
        self,
        media: List[Dict[str, Any]],
        artifact_id: Optional[str] = None,
        lang: str = "zh",
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
    ) -> Dict[str, Any]:
        args = {"media": media, "lang": lang}
        if artifact_id:
            args["artifact_id"] = artifact_id
        return await self._call_storyline_api("split_shots", args)


class UnderstandClipsTool(StorylineBaseTool):
    """理解素材内容工具"""
    name: str = "storyline_understand_clips"
    description: str = "分析视频/图片内容，生成描述、情绪标签等语义信息。"
    
    async def _arun(
        self,
        media: List[Dict[str, Any]],
        artifact_id: Optional[str] = None,
        lang: str = "zh",
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
    ) -> Dict[str, Any]:
        args = {"media": media, "lang": lang}
        if artifact_id:
            args["artifact_id"] = artifact_id
        return await self._call_storyline_api("understand_clips", args)


class GenerateScriptTool(StorylineBaseTool):
    """生成视频脚本工具"""
    name: str = "storyline_generate_script"
    description: str = "根据主题和素材智能生成视频脚本，包括文案和画面描述。"
    
    async def _arun(
        self,
        theme: str,
        media: Optional[List[Dict[str, Any]]] = None,
        style: Optional[str] = None,
        artifact_id: Optional[str] = None,
        lang: str = "zh",
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
    ) -> Dict[str, Any]:
        args = {"theme": theme, "lang": lang}
        if media:
            args["media"] = media
        if style:
            args["style"] = style
        if artifact_id:
            args["artifact_id"] = artifact_id
        return await self._call_storyline_api("generate_script", args)


class SelectBGMTool(StorylineBaseTool):
    """选择背景音乐工具"""
    name: str = "storyline_select_bgm"
    description: str = "根据视频内容和情绪推荐合适的背景音乐。"
    
    async def _arun(
        self,
        mood: Optional[str] = None,
        script: Optional[Dict[str, Any]] = None,
        artifact_id: Optional[str] = None,
        lang: str = "zh",
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
    ) -> Dict[str, Any]:
        args = {"lang": lang}
        if mood:
            args["mood"] = mood
        if script:
            args["script"] = script
        if artifact_id:
            args["artifact_id"] = artifact_id
        return await self._call_storyline_api("select_bgm", args)


class PlanTimelineTool(StorylineBaseTool):
    """规划时间线工具"""
    name: str = "storyline_plan_timeline"
    description: str = "规划完整的视频时间线，安排镜头顺序、时长、转场等。"
    
    async def _arun(
        self,
        media: Optional[List[Dict[str, Any]]] = None,
        script: Optional[Dict[str, Any]] = None,
        bgm: Optional[Dict[str, Any]] = None,
        artifact_id: Optional[str] = None,
        lang: str = "zh",
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
    ) -> Dict[str, Any]:
        args = {"lang": lang}
        if media:
            args["media"] = media
        if script:
            args["script"] = script
        if bgm:
            args["bgm"] = bgm
        if artifact_id:
            args["artifact_id"] = artifact_id
        return await self._call_storyline_api("plan_timeline", args)


class RenderVideoTool(StorylineBaseTool):
    """渲染视频工具"""
    name: str = "storyline_render_video"
    description: str = "根据时间线渲染最终视频。"
    
    async def _arun(
        self,
        timeline: Dict[str, Any],
        artifact_id: Optional[str] = None,
        lang: str = "zh",
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
    ) -> Dict[str, Any]:
        args = {"timeline": timeline, "lang": lang}
        if artifact_id:
            args["artifact_id"] = artifact_id
        return await self._call_storyline_api("render_video", args)


class LocalASRTool(StorylineBaseTool):
    """语音识别工具"""
    name: str = "storyline_local_asr"
    description: str = "对视频进行语音识别，生成字幕文本和时间戳。"
    
    async def _arun(
        self,
        media: List[Dict[str, Any]],
        artifact_id: Optional[str] = None,
        lang: str = "zh",
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
    ) -> Dict[str, Any]:
        args = {"media": media, "lang": lang}
        if artifact_id:
            args["artifact_id"] = artifact_id
        return await self._call_storyline_api("local_asr", args)


class SpeechRoughCutTool(StorylineBaseTool):
    """口播视频粗剪工具"""
    name: str = "storyline_speech_rough_cut"
    description: str = "基于语音识别的口播视频粗剪，自动去除口头禅和重复内容。"
    
    async def _arun(
        self,
        media: List[Dict[str, Any]],
        asr_result: Optional[Dict[str, Any]] = None,
        artifact_id: Optional[str] = None,
        lang: str = "zh",
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
    ) -> Dict[str, Any]:
        args = {"media": media, "lang": lang}
        if asr_result:
            args["asr_result"] = asr_result
        if artifact_id:
            args["artifact_id"] = artifact_id
        return await self._call_storyline_api("speech_rough_cut", args)


class GenerateAITransitionTool(StorylineBaseTool):
    """AI 转场生成工具"""
    name: str = "storyline_generate_ai_transition"
    description: str = "基于相邻镜头的首尾画面和描述自动生成 AI 转场。"
    
    async def _arun(
        self,
        from_clip: Dict[str, Any],
        to_clip: Dict[str, Any],
        description: Optional[str] = None,
        artifact_id: Optional[str] = None,
        lang: str = "zh",
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
    ) -> Dict[str, Any]:
        args = {"from_clip": from_clip, "to_clip": to_clip, "lang": lang}
        if description:
            args["description"] = description
        if artifact_id:
            args["artifact_id"] = artifact_id
        return await self._call_storyline_api("generate_ai_transition", args)


class ReadNodeHistoryTool(StorylineBaseTool):
    """读取节点历史工具"""
    name: str = "storyline_read_node_history"
    description: str = "通过 artifact_id 获取之前任意节点的执行结果。"
    
    async def _arun(
        self,
        query_artifact_id: str,
        artifact_id: Optional[str] = None,
        lang: str = "zh",
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
    ) -> Dict[str, Any]:
        args = {"query_artifact_id": query_artifact_id, "lang": lang}
        if artifact_id:
            args["artifact_id"] = artifact_id
        return await self._call_storyline_api("read_node_history", args)


# 工具注册列表
ALL_STORYLINE_TOOLS = [
    LoadMediaTool,
    SearchMediaTool,
    SplitShotsTool,
    UnderstandClipsTool,
    GenerateScriptTool,
    SelectBGMTool,
    PlanTimelineTool,
    RenderVideoTool,
    LocalASRTool,
    SpeechRoughCutTool,
    GenerateAITransitionTool,
    ReadNodeHistoryTool,
]


def get_storyline_tools() -> List[BaseTool]:
    """
    获取所有 FireRed-OpenStoryline MCP 工具实例
    
    Returns:
        LangChain 工具列表
    """
    logger.info("Creating Storyline MCP tools")
    return [tool_cls() for tool_cls in ALL_STORYLINE_TOOLS]


async def call_storyline_tool_direct(
    tool_name: str,
    arguments: dict,
    session_id: Optional[str] = None
) -> dict:
    """
    直接通过 HTTP 调用 Storyline MCP 工具
    
    Args:
        tool_name: 工具名称
        arguments: 工具参数
        session_id: 会话 ID，默认使用配置中的值
        
    Returns:
        工具执行结果
    """
    import httpx
    
    session_id = session_id or STORYLINE_SESSION_ID
    
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                STORYLINE_MCP_URL,
                headers={
                    "Content-Type": "application/json",
                    "X-Storyline-Session-Id": session_id,
                },
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": tool_name,
                        "arguments": arguments
                    }
                }
            )
            response.raise_for_status()
            result = response.json()
            
            if "error" in result:
                raise StorylineMCPError(f"Tool execution failed: {result['error']}")
            
            return result.get("result", {})
            
    except httpx.HTTPError as e:
        logger.error(f"HTTP error calling Storyline tool: {e}")
        raise StorylineMCPError(f"HTTP error: {e}")
    except Exception as e:
        logger.error(f"Error calling Storyline tool: {e}")
        raise StorylineMCPError(f"Error: {e}")


@asynccontextmanager
async def storyline_mcp_session():
    """
    Storyline MCP 会话上下文管理器
    
    使用示例:
        async with storyline_mcp_session() as session:
            result = await session.call_tool("load_media", {"inputs": [...]})
    """
    class SimpleSession:
        def __init__(self, session_id: str):
            self.session_id = session_id
            
        async def list_tools(self):
            return STORYLINE_TOOLS_INFO
        
        async def call_tool(self, name: str, args: Dict[str, Any]):
            return await call_storyline_tool_direct(name, args, self.session_id)
    
    try:
        yield SimpleSession(STORYLINE_SESSION_ID)
    finally:
        pass

