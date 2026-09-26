import ChatHeader from "./components/ChatHeader";
import MessageList from "./components/MessageList";
import SuggestedQuestions from "./components/SuggestedQuestions";
import ChatInput from "./components/ChatInput";
import ChatContainer from "./components/ChatContainer";

export default function Home() {
  return (
    <main className="flex flex-1 items-center justify-center bg-zinc-50 p-4 dark:bg-black">
      <ChatContainer />
    </main>
  );
}