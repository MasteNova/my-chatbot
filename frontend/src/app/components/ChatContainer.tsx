"use client";

import { useEffect, useRef, useState } from "react";
import ChatHeader from "./ChatHeader";
import MessageList, { type Message } from "./MessageList";
import SuggestedQuestions from "./SuggestedQuestions";
import ChatInput from "./ChatInput";

const INITIAL_MESSAGES: Message[] = [
  {
    role: "assistant",
    content:
      "Hi! I'm Mastewal's assistant. Ask me anything about his skills, projects, experience, or work.",
  },
];

// Temporary fake replies — removed once the real backend is connected.
function fakeReply(question: string): string {
  const q = question.toLowerCase();
  if (q.includes("project")) {
    return "Mastewal has built projects across several areas, including Campus Gig, several e-commerce applications, Kikis Store, a hotel system, LifePilot, and Mini Jarvis.";
  }
  if (q.includes("tech") || q.includes("stack")) {
    return "He works mostly with JavaScript, React, Next.js, Node.js, Express.js, Python, FastAPI, PostgreSQL, and MongoDB, with a growing focus on LLMs and RAG.";
  }
  if (q.includes("study") || q.includes("school") || q.includes("education")) {
    return "He is currently studying Software Engineering at Arba Minch Institute of Technology, and learning AI application engineering on the side.";
  }
  if (q.includes("hire") || q.includes("contact") || q.includes("work")) {
    return "Yes — he's open to opportunities. You can reach him at realmasmol@gmail.com.";
  }
  return "I don't have that information yet. Once the real knowledge base is connected, I'll be able to answer properly.";
}

export default function ChatContainer() {
  const [messages, setMessages] = useState<Message[]>(INITIAL_MESSAGES);
  const [isTyping, setIsTyping] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom whenever messages or typing state change
  useEffect(() => {
    const el = scrollRef.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [messages, isTyping]);

  function sendMessage(text: string) {
    const trimmed = text.trim();
    if (!trimmed || isTyping) return;

    const userMessage: Message = { role: "user", content: trimmed };
    setMessages((prev) => [...prev, userMessage]);
    setIsTyping(true);

    // Fake delay — replaced by real backend call in Phase 3/4
    setTimeout(() => {
      const reply: Message = {
        role: "assistant",
        content: fakeReply(trimmed),
      };
      setMessages((prev) => [...prev, reply]);
      setIsTyping(false);
    }, 600);
  }

  return (
    <div className="flex h-[90vh] w-full max-w-2xl flex-col overflow-hidden rounded-2xl border border-zinc-200 bg-white shadow-sm dark:border-zinc-800 dark:bg-zinc-950">
      <ChatHeader />
      <div ref={scrollRef} className="flex flex-1 flex-col overflow-y-auto">
        <MessageList messages={messages} isTyping={isTyping} />
      </div>
      {messages.length <= 1 && (
        <SuggestedQuestions onSelect={sendMessage} />
      )}
      <ChatInput onSend={sendMessage} disabled={isTyping} />
    </div>
  );
}