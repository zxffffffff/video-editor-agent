import { 
  ThreadPrimitive,
  ComposerPrimitive,
  MessagePrimitive,
  AuiIf,
  useAuiState
} from '@assistant-ui/react';
import { ArrowUpIcon } from 'lucide-react';

export function ChatInterface() {
  return (
    <ThreadPrimitive.Root className="flex h-full flex-col bg-gray-50">
      {/* 顶部标题栏 */}
      <header className="px-4 py-3 border-b bg-white shadow-sm flex items-center justify-between">
        <h1 className="text-lg font-semibold text-gray-800">Video Editor Agent</h1>
        <AssistantStateIndicator />
      </header>
      
      {/* 聊天消息区域 */}
      <ThreadPrimitive.Viewport className="flex flex-1 flex-col gap-3 overflow-y-auto p-4">
        {/* 空状态 */}
        <AuiIf condition={(s) => s.thread.isEmpty}>
          <div className="flex flex-col items-center justify-center h-full text-center">
            <h2 className="text-2xl font-semibold text-gray-800 mb-2">
              欢迎使用 Video Editor Agent
            </h2>
            <p className="text-gray-600">
              告诉我您需要做什么，我会帮您完成
            </p>
          </div>
        </AuiIf>
        
        {/* 消息列表 */}
        <ThreadPrimitive.Messages>
          {({ message }) => {
            if (message.role === "user") return <UserMessage />;
            return <AssistantMessage />;
          }}
        </ThreadPrimitive.Messages>
        
        {/* 底部输入框（粘性定位） */}
        <ThreadPrimitive.ViewportFooter className="sticky bottom-0 pt-2">
          <ComposerPrimitive.Root className="flex w-full flex-col rounded-2xl border border-gray-300 bg-white shadow-sm">
            <ComposerPrimitive.Input 
              placeholder="输入消息，例如：帮我分析视频素材..."
              className="min-h-12 w-full resize-none bg-transparent px-4 py-3 text-sm focus:outline-none"
              rows={1}
            />
            <div className="flex items-center justify-end px-3 pb-3">
              <ComposerPrimitive.Send className="flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-500 text-white text-sm font-medium hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors">
                <ArrowUpIcon className="w-4 h-4" />
                <span>发送</span>
              </ComposerPrimitive.Send>
            </div>
          </ComposerPrimitive.Root>
        </ThreadPrimitive.ViewportFooter>
      </ThreadPrimitive.Viewport>
    </ThreadPrimitive.Root>
  );
}

// 加载状态指示器
function AssistantStateIndicator() {
  const state = useAuiState((s) => s.thread.isRunning);
  
  if (!state) return null;
  
  return (
    <div className="flex items-center gap-2 text-sm text-gray-600">
      <div className="w-4 h-4 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
      <span>思考中...</span>
    </div>
  );
}

// 用户消息组件
function UserMessage() {
  return (
    <MessagePrimitive.Root className="flex justify-end">
      <div className="max-w-[80%] rounded-2xl bg-blue-500 px-4 py-3 text-sm text-white shadow-sm">
        <MessagePrimitive.Parts />
      </div>
    </MessagePrimitive.Root>
  );
}

// AI 助手消息组件
function AssistantMessage() {
  return (
    <MessagePrimitive.Root className="flex justify-start">
      <div className="max-w-[80%] rounded-2xl bg-white border border-gray-200 px-4 py-3 text-sm shadow-sm">
        <MessagePrimitive.Parts />
      </div>
    </MessagePrimitive.Root>
  );
}
