import { AssistantRuntimeProvider } from '@assistant-ui/react';
import { useVideoEditorAssistant } from './lib/assistant-config';
import { ChatInterface } from './components/ChatInterface';

function App() {
  const runtime = useVideoEditorAssistant();
  
  return (
    <AssistantRuntimeProvider runtime={runtime}>
      <ChatInterface />
    </AssistantRuntimeProvider>
  );
}

export default App;
