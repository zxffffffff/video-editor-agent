#!/usr/bin/env python3
"""Backend API 测试脚本

测试 Backend 服务的关键端点，确保接口正常工作。

使用方法：
    cd /Volumes/Colorful_4T/ZXF_Projects/video-editor-agent
    python scripts/test.py
"""

import sys
import json
import time
import requests
from typing import Optional

# Backend 配置
BACKEND_URL = "http://localhost:10201"
TIMEOUT = 30  # 秒


def print_header(title: str):
    """打印标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_success(message: str):
    """打印成功信息"""
    print(f"✅ {message}")


def print_error(message: str):
    """打印错误信息"""
    print(f"❌ {message}")


def print_info(message: str):
    """打印信息"""
    print(f"ℹ️  {message}")


def test_health() -> bool:
    """测试健康检查端点"""
    print_header("测试 1: 健康检查 (/api/health)")
    
    try:
        response = requests.get(f"{BACKEND_URL}/api/health", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "ok":
                print_success("健康检查通过")
                print_info(f"响应: {json.dumps(data, ensure_ascii=False)}")
                return True
            else:
                print_error(f"健康状态异常: {data}")
                return False
        else:
            print_error(f"HTTP {response.status_code}: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print_error("无法连接到 Backend 服务")
        print_info("请确认 Backend 是否启动: http://localhost:10201")
        return False
    except Exception as e:
        print_error(f"测试失败: {e}")
        return False


def test_chat() -> bool:
    """测试聊天接口"""
    print_header("测试 2: 聊天接口 (/api/chat)")
    
    test_message = "你好，请简单回复"
    
    print_info(f"发送消息: {test_message}")
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/chat",
            json={
                "messages": [
                    {"role": "user", "content": test_message}
                ]
            },
            stream=True,
            timeout=TIMEOUT
        )
        
        if response.status_code != 200:
            print_error(f"HTTP {response.status_code}: {response.text}")
            return False
        
        print_success("收到响应，开始接收流式数据...")
        
        # 读取流式响应
        full_response = ""
        chunk_count = 0
        
        for line in response.iter_lines():
            if line:
                line_str = line.decode('utf-8')
                
                # Vercel AI SDK 格式: 0:"token"\n
                if line_str.startswith("0:"):
                    try:
                        token = json.loads(line_str[2:])
                        full_response += token
                        chunk_count += 1
                        
                        # 每 10 个 chunk 打印一次进度
                        if chunk_count % 10 == 0:
                            print_info(f"已接收 {chunk_count} 个数据块...")
                    except json.JSONDecodeError:
                        print_error(f"数据块解析失败: {line_str}")
                
                # 错误消息: e:{"type": "error", ...}
                elif line_str.startswith("e:"):
                    print_error(f"收到错误: {line_str[2:]}")
                    return False
        
        # 打印完整响应
        print_header("测试结果")
        print_info(f"总数据块: {chunk_count}")
        print_info(f"完整响应:\n{full_response}")
        
        if full_response:
            print_success("聊天接口测试通过")
            return True
        else:
            print_error("未收到任何响应内容")
            return False
            
    except requests.exceptions.Timeout:
        print_error("请求超时")
        return False
    except Exception as e:
        print_error(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print_header("Backend API 测试")
    print_info(f"Backend URL: {BACKEND_URL}")
    print_info(f"超时时间: {TIMEOUT} 秒")
    
    # 测试 1: 健康检查
    health_ok = test_health()
    
    if not health_ok:
        print("\n❌ 健康检查失败，请检查 Backend 服务是否正常运行")
        sys.exit(1)
    
    # 测试 2: 聊天接口
    chat_ok = test_chat()
    
    # 总结
    print_header("测试总结")
    
    if health_ok and chat_ok:
        print_success("所有测试通过！Backend API 正常工作")
        print("\n现在可以在浏览器中访问:")
        print(f"  Frontend: http://localhost:10202")
        print(f"  Backend API Docs: {BACKEND_URL}/docs")
        sys.exit(0)
    else:
        print_error("部分测试失败")
        print("\n请查看上述错误信息并修复问题")
        sys.exit(1)


if __name__ == "__main__":
    main()
