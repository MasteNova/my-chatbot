"use client";

import { useEffect, useRef, useState, useTransition } from "react";
import ChatHeader from "./ChatHeader";
import MessageList, { type Message } from "./MessageList";
import SuggestedQuestions from "./SuggestedQuestions";
import ChatInput from "./ChatInput";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

const INITIAL_MESSAGES: Message[] = [
  {
    role: "assistant",
    content:
      "SYSTEM ONLINE. I'm Mastewal's AI assistant. Ask me about his full-stack builds, architecture decisions, engineering stack, or experience.",
  },
];

export default function ChatContainer() {
  const [messages, setMessages] = useState<Message[]>(INITIAL_MESSAGES);
  const [isTyping, setIsTyping] = useState(false);
  const [latency, setLatency] = useState<number | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);
  const [, startTransition] = useTransition();

  // Smooth auto-scroll to latest message
  useEffect(() => {
    const el = scrollRef.current;
    if (el) {
      el.scrollTo({
        top: el.scrollHeight,
        behavior: "smooth",
      });
    }
  }, [messages, isTyping]);

  // Global keyboard shortcut: Cmd+K / Ctrl+K clears chat
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        handleReset();
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isTyping]);

  function handleReset() {
    if (isTyping) return;
    setMessages(INITIAL_MESSAGES);
    setLatency(null);
  }

  async function sendMessage(text: string) {
    const trimmed = text.trim();
    if (!trimmed || isTyping) return;

    const userMessage: Message = { role: "user", content: trimmed };
    const nextMessages = [...messages, userMessage];

    startTransition(() => {
      setMessages(nextMessages);
      setIsTyping(true);
    });

    const startTime = performance.now();

    try {
      const history = nextMessages
        .slice(1)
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
      const elapsed = Math.round(performance.now() - startTime);
      setLatency(elapsed);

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
            "⚠️ Connection terminated. Make sure the backend cluster is running on localhost:8000.",
        },
      ]);
    } finally {
      setIsTyping(false);
    }
  }

  return (
    <div className="relative flex h-[94vh] w-full max-w-3xl flex-col overflow-hidden rounded-2xl border-2 border-black bg-white shadow-[8px_8px_0px_0px_rgba(0,0,0,1)] transition-all dark:border-white dark:bg-black dark:shadow-[8px_8px_0px_0px_rgba(255,255,255,1)]">
      {/* ⚡ Scanline Overlay for subtle retro-modern vibe */}
      <div className="pointer-events-none absolute inset-0 z-20 bg-[linear-gradient(rgba(18,16,16,0)_50%,rgba(0,0,0,0.03)_50%)] bg-[length:100%_4px] opacity-40 dark:bg-[linear-gradient(rgba(255,255,255,0)_50%,rgba(255,255,255,0.02)_50%)]" />

      {/* 🤖 Header */}
      <ChatHeader onReset={handleReset} activeModel="Mastewal 4.5 Core" />

      {/* 💬 Conversation Stream */}
      <div
        ref={scrollRef}
        className="relative z-10 flex flex-1 flex-col overflow-y-auto px-2 py-4 scrollbar-thin scrollbar-track-transparent scrollbar-thumb-black dark:scrollbar-thumb-white sm:px-4"
      >
        <MessageList messages={messages} isTyping={isTyping} />
      </div>

      {/* 💡 Suggested Prompts (Only on welcome screen) */}
      {messages.length <= 1 && (
        <div className="relative z-10 border-t border-dashed border-black/10 px-4 py-2 dark:border-white/10">
          <SuggestedQuestions onSelect={sendMessage} />
        </div>
      )}

      {/* ⌨️ Bottom Bar: Input + Hardware Telemetry */}
      <div className="relative z-10 flex flex-col border-t-2 border-black bg-zinc-50 dark:border-white dark:bg-zinc-950">
        <ChatInput onSend={sendMessage} disabled={isTyping} />

        {/* 📊 Telemetry Bar */}
        <div className="flex items-center justify-between border-t border-black/10 px-4 py-1.5 text-[10px] font-mono tracking-wider uppercase text-zinc-500 dark:border-white/10 dark:text-zinc-400">
          <div className="flex items-center gap-2">
            <span className="inline-block h-1.5 w-1.5 rounded-full bg-emerald-500 animate-pulse" />
            <span>PORT 8000</span>
            {latency && <span>• {latency}ms</span>}
          </div>
          <div className="flex items-center gap-3">
            <span>{messages.length} msgs</span>
            <span className="hidden sm:inline">Reset: ⌘K</span>
          </div>
        </div>
      </div>
    </div>
  );
}