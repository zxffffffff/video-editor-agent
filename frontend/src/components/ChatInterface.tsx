import { 
  ThreadPrimitive,
  ComposerPrimitive,
  MessagePrimitive,
  useMessage
} from '@assistant-ui/react';
import { MarkdownTextPrimitive } from '@assistant-ui/react-markdown';

export function ChatInterface() {
  return (
    <div className="h-screen flex flex-col bg-gray-50">
      {/* 顶部标题栏 */}
      <header className="px-4 py-3 border-b bg-white shadow-sm">
        <h1 className="text-lg font-semibold text-gray-800">Video Editor Agent</h1>
      </header>
      
      {/* 聊天消息区域 */}
      <main className="flex-1 overflow-y-auto p-4">
        <ThreadPrimitive.Viewport className="max-w-3xl mx-auto">
          <ThreadPrimitive.Messages 
            components={{
              UserMessage: UserMessage,
              AssistantMessage: AssistantMessage,
            }}
          />
        </ThreadPrimitive.Viewport>
      </main>
      
      {/* 底部输入框 */}
      <footer className="border-t bg-white p-4">
        <div className="max-w-3xl mx-auto">
          <ComposerPrimitive.Root className="flex items-end gap-2">
            <ComposerPrimitive.Input 
              className="flex-1 resize-none rounded-lg border border-gray-300 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="Type a message..."
            />
            <ComposerPrimitive.Send className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:opacity-50">
              Send
            </ComposerPrimitive.Send>
          </ComposerPrimitive.Root>
        </div>
      </footer>
    </div>
  );
}

function UserMessage() {
  return (
    <MessagePrimitive.Root className="flex justify-end mb-4">
      <div className="max-w-[70%] rounded-lg bg-blue-500 text-white px-4 py-2">
        <MessagePrimitive.Content />
      </div>
    </MessagePrimitive.Root>
  );
}

function AssistantMessage() {
  const message = useMessage();
  
  return (
    <MessagePrimitive.Root className="flex justify-start mb-4">
      <div className="max-w-[70%] rounded-lg bg-white border border-gray-200 px-4 py-2">
        {message.parts?.map((part, index) => {
          if (part.type === 'text') {
            return (
              <MarkdownTextPrimitive 
                key={index} 
                content={part.content} 
                className="prose prose-sm max-w-none"
              />
            );
          }
          return null;
        })}
      </div>
    </MessagePrimitive.Root>
  );
}
