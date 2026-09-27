"use client";

import { useEffect, useRef, useState } from "react";
import ChatHeader from "./ChatHeader";
import MessageList, { type Message } from "./MessageList";
import SuggestedQuestions from "./SuggestedQuestions";
import ChatInput from "./ChatInput";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

const INITIAL_MESSAGES: Message[] = [
  {
    role: "assistant",
    content:
      "Hi! I'm Mastewal's assistant. Ask me anything about his skills, projects, experience, or work.",
  },
];

export default function ChatContainer() {
  const [messages, setMessages] = useState<Message[]>(INITIAL_MESSAGES);
  const [isTyping, setIsTyping] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = scrollRef.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [messages, isTyping]);

  async function sendMessage(text: string) {
    const trimmed = text.trim();
    if (!trimmed || isTyping) return;

    const userMessage: Message = { role: "user", content: trimmed };
    const nextMessages = [...messages, userMessage];

    setMessages(nextMessages);
    setIsTyping(true);

    try {
      // Send the conversation so far (excluding the initial greeting)
      // as history to the backend. Trim to the last 10 turns.
      const history = nextMessages
        .slice(1) // drop the initial assistant greeting
        .slice(-10)
        .map((m) => ({ role: m.role, content: m.content }));

      const res = await fetch(`${API_URL}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: trimmed,
          history,
        }),
      });

      if (!res.ok) {
        throw new Error(`Request failed with status ${res.status}`);
      }

      const data: { reply: string } = await res.json();

      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: data.reply },
      ]);
    } catch (err) {
      console.error("Chat request failed:", err);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content:
            "Sorry — I couldn't reach the server. Please try again in a moment.",
        },
      ]);
    } finally {
      setIsTyping(false);
    }
  }

  return (
    <div className="flex h-[90vh] w-full max-w-2xl flex-col overflow-hidden rounded-2xl border border-zinc-200 bg-white shadow-sm dark:border-zinc-800 dark:bg-zinc-950">
      <ChatHeader />
      <div ref={scrollRef} className="flex flex-1 flex-col overflow-y-auto">
        <MessageList messages={messages} isTyping={isTyping} />
      </div>
      {messages.length <= 1 && <SuggestedQuestions onSelect={sendMessage} />}
      <ChatInput onSend={sendMessage} disabled={isTyping} />
    </div>
  );
}