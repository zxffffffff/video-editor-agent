#!/bin/bash
# init.sh - 初始化 video-editor-agent 项目

set -e

echo "🚀 初始化 Video Editor Agent 项目"
echo "=================================="

# 检查 Python 版本
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 未安装，请先安装 Python 3.12+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo "✅ Python 版本: $PYTHON_VERSION"

# 检查 Node.js 版本
if ! command -v node &> /dev/null; then
    echo "❌ Node.js 未安装，请先安装 Node.js"
    exit 1
fi

NODE_VERSION=$(node --version)
echo "✅ Node.js 版本: $NODE_VERSION"

# 检查 uv
if ! command -v uv &> /dev/null; then
    echo "⚠️  uv 未安装，正在安装..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    source $HOME/.local/bin/env
fi

UV_VERSION=$(uv --version)
echo "✅ uv 版本: $UV_VERSION"

echo ""
echo "📦 安装 Backend 依赖..."
cd backend
uv sync
echo "✅ Backend 依赖安装完成"

echo ""
echo "📦 安装 Frontend 依赖..."
cd ../frontend
npm install
echo "✅ Frontend 依赖安装完成"

echo ""
echo "🔧 配置环境变量..."
cd ../backend
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✅ 已创建 .env 文件，请编辑该文件配置 LLM 参数"
else
    echo "✅ .env 文件已存在"
fi

echo ""
echo "=================================="
echo "✨ 初始化完成！"
echo ""
echo "下一步："
echo "1. 编辑 backend/.env 文件配置 LLM 参数"
echo "2. 运行 ./run.sh 启动服务"
echo "=================================="
