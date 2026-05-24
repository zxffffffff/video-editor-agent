import { AssistantRuntimeProvider } from '@assistant-ui/react';
import { useVideoEditorAssistant } from './lib/assistant-config';
import { ChatInterface } from './components/ChatInterface';

function AppContent() {
  const assistant = useVideoEditorAssistant();
  
  return (
    <AssistantRuntimeProvider runtime={assistant}>
      <ChatInterface />
    </AssistantRuntimeProvider>
  );
}

function App() {
  return <AppContent />;
}

export default App;
