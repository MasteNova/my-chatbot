"use client";

import { useMemo } from "react";
import MessageBubble from "./MessageBubble";
import TypingIndicator from "./TypingIndicator";

type Role = "user" | "assistant";

export interface Message {
  role: Role;
  content: string;
  timestamp?: string;
}

interface MessageListProps {
  messages: Message[];
  isTyping?: boolean;
}

export default function MessageList({
  messages,
  isTyping = false,
}: MessageListProps) {
  // Static session timestamp for terminal authenticity
  const sessionStartTime = useMemo(() => {
    const d = new Date();
    return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
  }, []);

  return (
    <div className="flex flex-col gap-4 px-2 py-3 sm:px-4">
      {/* 🏁 Terminal Session Marker */}
      <div className="flex items-center justify-center gap-3 py-2 text-[10px] font-mono tracking-widest uppercase text-zinc-400 dark:text-zinc-600">
        <span className="h-px flex-1 bg-black/10 dark:bg-white/10" />
        <span className="flex items-center gap-1.5 rounded border border-black/10 bg-zinc-50 px-2 py-0.5 dark:border-white/10 dark:bg-zinc-950">
          <span className="h-1 w-1 rounded-full bg-emerald-500" />
          SESSION INITIATED [{sessionStartTime}]
        </span>
        <span className="h-px flex-1 bg-black/10 dark:bg-white/10" />
      </div>

      {/* 💬 Message Log Stream */}
      {messages.map((message, i) => (
        <MessageBubble
          key={i}
          role={message.role}
          content={message.content}
        />
      ))}

      {/* 🤖 Active Typing / Processing State */}
      {isTyping && <TypingIndicator />}
    </div>
  );
}