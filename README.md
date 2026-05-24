# video editor agent
Agent loop + WebUI，素材分析和剪辑能力通过 MCP 注入

## 背景

目前没有完全开源的“AI协助时间线剪辑”的项目，所以我打算基于这些开源项目自己做一个

1. **Shotcut** 一个PC端的**开源视频剪辑软件**，基于 Qt/qml 和 C++编写，底层多媒体库是 mlt 纯C++，剪辑功能非常专业且完整，但是没有AI能力。
2. **FireRed-OpenStoryline** 小红书开源的 **AI 视频剪辑 Agent**，基于 Python + 本地部署的模型 + 云端 LLM API，可以生成一些很不错的短片，但是剪辑能力很弱。
3. **OpenTimelineIO(OTIO)** 剪辑草稿标准协议，可以基于这个做Undo/Redo和Diff能力。

我希望基于这些开源的项目，制作一个自动化剪辑 agent，集成各种 AI 能力能够帮我自动分析理解本地的视频素材，像导演一样规划镜头并完成**粗剪**，然后和我人工协同完成**精剪**，最终输出**高质量**成片。

----

技术方面大概思路是：
1. 本地部署一个 agent server，业务逻辑和数据在这里管理（使用 python langgraph 实现 agent loop）
2. 本地部署一个 webui server 前端页面服务，提供 human-in-the-loop 的交互操作（使用 assistant-ai 实现 ，通过HTTP/SSE 和 agent server 通讯，前后端分离）
3. NLE 剪辑软件通过 webview 将前端页面集成到 Shotcut 中（webui 和 Qt 不直接通讯，所有操作只经过 agent server）
4. 将 NLE 剪辑软件的调色/时间线等能力包装成 MCP 提供给 agent server
5. 将 FireRed-OpenStoryline 实现的素材分析等能力作为 MCP 提供给 agent server

大概这样：agent_server --MCP--> FireRed-OpenStoryline
        agent_server --MCP--> 剪辑软件
        agent_server 记录 OTIO 数据和快照（Source of Truth）

----

我的需求是：
- 视频类型：vlog、旅拍、运动、亲子、偶尔长视频情绪短片
- 素材类型：手机、微单、pocket、运动相机、无人机
- AI 功能：太复杂不自己做，从开源里面做集成，有什么用什么
- 部署方式：本地PC运行（mac优先），我没有服务器
- 技术栈偏好：Qt/C++、Python/Langgraph、Web/React/assistant-ai、JSON-RPC 2.0 通讯协议
- 大模型：本地跑一些4～9B的小LLM + 买了云服务的付费LLM可以用
- 版权和隐私问题：不考虑版权和隐私，我自己个人本地部署用


## 快速开始

### 1. 初始化项目

```bash
./init.sh
```

这将自动安装所有依赖并创建配置文件。

### 2. 配置环境变量

编辑 `backend/.env` 文件，配置 LLM 和 MCP 参数：

```bash
# LLM 配置
SIMPLE_LLM_API_KEY=
SIMPLE_LLM_BASE_URL=http://localhost:10101/v1
SIMPLE_LLM_MODEL=Qwen3.5-0.8B

# MCP 服务器配置（FireRed-OpenStoryline）
STORYLINE_MCP_URL=http://localhost:8001/mcp
STORYLINE_SESSION_ID=video_editor_agent_001
```

### 3. 启动 FireRed-OpenStoryline MCP 服务器

首先启动 FireRed-OpenStoryline 的 MCP 服务器，暴露视频处理能力：

```bash
cd ../FireRed-OpenStoryline
# 确保已配置好 config.toml
PYTHONPATH=src python -m open_storyline.mcp.server
```

MCP 服务器将在 http://localhost:8001/mcp 启动

### 4. 启动 video-editor-agent 服务

```bash
./run.sh
```

服务将在以下地址启动：
- Frontend: http://localhost:10202
- Backend API: http://localhost:10201/docs

## 集成的 FireRed-OpenStoryline 能力

通过 MCP 协议，video-editor-agent 可以访问以下 FireRed-OpenStoryline 的能力：

1. **storyline_load_media** - 加载和索引素材文件
2. **storyline_search_media** - 在线搜索媒体素材
3. **storyline_split_shots** - 视频镜头分割
4. **storyline_understand_clips** - 视频内容语义分析
5. **storyline_generate_script** - 智能生成视频脚本
6. **storyline_select_bgm** - 背景音乐推荐
7. **storyline_plan_timeline** - 视频时间线规划
8. **storyline_render_video** - 最终视频渲染
9. **storyline_local_asr** - 本地语音识别
10. **storyline_speech_rough_cut** - 口播视频粗剪
11. **storyline_generate_ai_transition** - AI 转场生成
12. **storyline_read_node_history** - 读取节点执行历史

---

## 技术方案

![技术方案](./docs/技术方案.png)
