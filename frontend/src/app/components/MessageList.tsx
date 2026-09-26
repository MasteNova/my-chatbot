import MessageBubble from "./MessageBubble";
import TypingIndicator from "./TypingIndicator";

type Role = "user" | "assistant";

export interface Message {
  role: Role;
  content: string;
}

interface MessageListProps {
  messages: Message[];
  isTyping?: boolean;
}

export default function MessageList({
  messages,
  isTyping = false,
}: MessageListProps) {
  return (
    <div className="flex flex-col gap-3 px-4 py-4">
      {messages.map((message, i) => (
        <MessageBubble key={i} role={message.role} content={message.content} />
      ))}
      {isTyping && <TypingIndicator />}
    </div>
  );
}