"""FastAPI app 入口"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agent_server.api.chat import router as chat_router

app = FastAPI(title="Video Editor Agent Server")

# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:10202", "http://127.0.0.1:10202"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(chat_router)


@app.get("/api/health")
async def health():
    """健康检查端点"""
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run("agent_server.main:app", host="0.0.0.0", port=10201, reload=True)
