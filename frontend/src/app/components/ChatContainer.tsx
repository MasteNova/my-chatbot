"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import ChatHeader from "./ChatHeader";
import MessageList, { type Message } from "./MessageList";
import SuggestedQuestions from "./SuggestedQuestions";
import ChatInput from "./ChatInput";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const STORAGE_KEY = "ask_mastewal_history_v1";
const REQUEST_TIMEOUT_MS = 150_000;

const INITIAL_MESSAGES: Message[] = [
  {
    role: "assistant",
    content:
      "SYSTEM ONLINE. I'm Mastewal's AI assistant. Ask me about his full-stack builds, architecture decisions, engineering stack, or experience.",
  },
];

export default function ChatContainer() {
  const [messages, setMessages] = useState<Message[]>(INITIAL_MESSAGES);
  const [isGenerating, setIsGenerating] = useState(false);
  const [isWaitingFirstToken, setIsWaitingFirstToken] = useState(false);
  const [latency, setLatency] = useState<number | null>(null);
  const [hydrated, setHydrated] = useState(false);

  const scrollRef = useRef<HTMLDivElement>(null);
  const abortRef = useRef<AbortController | null>(null);

  // Load saved chat history from localStorage on mount
  useEffect(() => {
    const id = requestAnimationFrame(() => {
      try {
        const raw = localStorage.getItem(STORAGE_KEY);
        if (raw) {
          const parsed = JSON.parse(raw);
          if (Array.isArray(parsed) && parsed.length > 0) {
            setMessages(parsed);
          }
        }
      } catch {
        // Ignore corrupt localStorage
      } finally {
        setHydrated(true);
      }
    });
    return () => cancelAnimationFrame(id);
  }, []);

  // Persist chat history to localStorage
  useEffect(() => {
    if (!hydrated || isGenerating) return;
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(messages));
    } catch {
      // Ignore storage quota errors
    }
  }, [messages, hydrated, isGenerating]);

  // Smooth auto-scroll to latest message
  useEffect(() => {
    const el = scrollRef.current;
    if (el) {
      el.scrollTo({
        top: el.scrollHeight,
        behavior: "smooth",
      });
    }
  }, [messages, isWaitingFirstToken]);

  const handleStop = useCallback(() => {
    if (abortRef.current) {
      abortRef.current.abort();
      abortRef.current = null;
    }
  }, []);

  const handleReset = useCallback(() => {
    handleStop();
    setIsGenerating(false);
    setIsWaitingFirstToken(false);
    setMessages(INITIAL_MESSAGES);
    setLatency(null);
    try {
      localStorage.removeItem(STORAGE_KEY);
    } catch {
      // Ignore storage errors
    }
  }, [handleStop]);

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
  }, [handleReset]);

  async function sendMessage(text: string) {
    const trimmed = text.trim();
    if (!trimmed || isGenerating) return;

    // Build history BEFORE appending the new user message so it isn't sent twice
    const history = messages
      .slice(1)
      .slice(-10)
      .map((m) => ({ role: m.role, content: m.content }));

    const userMessage: Message = { role: "user", content: trimmed };
    setMessages((prev) => [...prev, userMessage]);
    setIsGenerating(true);
    setIsWaitingFirstToken(true);

    const controller = new AbortController();
    abortRef.current = controller;
    let timedOut = false;
    let timeoutId: ReturnType<typeof setTimeout> | null = null;
    const resetTimeout = () => {
      if (timeoutId !== null) clearTimeout(timeoutId);
      timeoutId = setTimeout(() => {
        timedOut = true;
        controller.abort();
      }, REQUEST_TIMEOUT_MS);
    };
    resetTimeout();
    const startTime = performance.now();

    let appendedAssistant = false;
    let receivedDone = false;

    try {
      const res = await fetch(`${API_URL}/chat/stream`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: trimmed,
          history,
        }),
        signal: controller.signal,
      });

      if (!res.ok) {
        let detail = `Request failed (${res.status})`;
        try {
          const errBody = await res.json();
          if (errBody?.detail) detail = errBody.detail;
        } catch {
          // Ignore non-JSON error body
        }
        throw new Error(detail);
      }

      if (!res.body) {
        throw new Error("Streaming is not supported by this browser.");
      }

      // Read the Server-Sent Events (SSE) stream chunk by chunk.
      // Each event is formatted by FastAPI as: `data: {"token": "..."}\n\n`
      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const events = buffer.split("\n\n");
        buffer = events.pop() ?? "";

        for (const event of events) {
          const line = event
            .split("\n")
            .find((l) => l.startsWith("data: "));
          if (!line) continue;

          const payload = JSON.parse(line.slice(6)) as {
            token?: string;
            done?: boolean;
            error?: string;
          };

          if (payload.error) {
            throw new Error(payload.error);
          }

          if (payload.done) {
            receivedDone = true;
          }

          if (payload.token) {
            if (!appendedAssistant) {
              appendedAssistant = true;
              setIsWaitingFirstToken(false);
              setMessages((prev) => [
                ...prev,
                { role: "assistant", content: payload.token ?? "" },
              ]);
            } else {
              setMessages((prev) => {
                const updated = [...prev];
                const last = updated[updated.length - 1];
                if (last && last.role === "assistant") {
                  updated[updated.length - 1] = {
                    ...last,
                    content: last.content + payload.token,
                  };
                }
                return updated;
              });
            }
          }
        }

        resetTimeout();
      }

      if (!receivedDone) {
        throw new Error(
          "The connection closed before the response finished. Please try again.",
        );
      }

      setLatency(Math.round(performance.now() - startTime));
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") {
        if (timedOut) {
          const notice = appendedAssistant
            ? "\n\n_Generation timed out; this response may be incomplete._"
            : "_The assistant is taking longer than expected. Please try again._";
          setMessages((prev) => {
            const updated = [...prev];
            const last = updated[updated.length - 1];
            if (appendedAssistant && last?.role === "assistant") {
              updated[updated.length - 1] = {
                ...last,
                content: last.content + notice,
              };
              return updated;
            }
            return [...updated, { role: "assistant", content: notice }];
          });
        } else if (!appendedAssistant) {
          setMessages((prev) => [
            ...prev,
            { role: "assistant", content: "_Generation stopped._" },
          ]);
        }
      } else {
        const msg =
          err instanceof Error && err.message
            ? err.message
            : "Could not reach the assistant service.";
        setMessages((prev) => [
          ...prev,
          { role: "assistant", content: `⚠️ ${msg}` },
        ]);
      }
    } finally {
      if (timeoutId !== null) clearTimeout(timeoutId);
      abortRef.current = null;
      setIsWaitingFirstToken(false);
      setIsGenerating(false);
    }
  }

  const apiHostLabel = API_URL.replace(/^https?:\/\//, "");

  return (
    <div className="relative flex h-[94vh] w-full max-w-3xl flex-col overflow-hidden rounded-2xl border-2 border-black bg-white shadow-[8px_8px_0px_0px_rgba(0,0,0,1)] transition-all dark:border-white dark:bg-black dark:shadow-[8px_8px_0px_0px_rgba(255,255,255,1)]">
      {/* ⚡ Scanline Overlay for subtle retro-modern vibe */}
      <div className="pointer-events-none absolute inset-0 z-20 bg-[linear-gradient(rgba(18,16,16,0)_50%,rgba(0,0,0,0.03)_50%)] bg-[length:100%_4px] opacity-40 dark:bg-[linear-gradient(rgba(255,255,255,0)_50%,rgba(255,255,255,0.02)_50%)]" />

      {/* 🤖 Header */}
      <ChatHeader onReset={handleReset} activeModel="RAG Assistant" />

      {/* 💬 Conversation Stream */}
      <div
        ref={scrollRef}
        className="relative z-10 flex flex-1 flex-col overflow-y-auto px-2 py-4 scrollbar-thin scrollbar-track-transparent scrollbar-thumb-black dark:scrollbar-thumb-white sm:px-4"
      >
        <MessageList messages={messages} isTyping={isWaitingFirstToken} />
      </div>

      {/* 💡 Suggested Prompts (Only on welcome screen) */}
      {messages.length <= 1 && (
        <div className="relative z-10 border-t border-dashed border-black/10 px-4 py-2 dark:border-white/10">
          <SuggestedQuestions onSelect={sendMessage} />
        </div>
      )}

      {/* ⌨️ Bottom Bar: Input + Hardware Telemetry */}
      <div className="relative z-10 flex flex-col border-t-2 border-black bg-zinc-50 dark:border-white dark:bg-zinc-950">
        <ChatInput
          onSend={sendMessage}
          onStop={handleStop}
          disabled={isGenerating}
          isGenerating={isGenerating}
        />

        {/* 📊 Telemetry Bar */}
        <div className="flex items-center justify-between border-t border-black/10 px-4 py-1.5 text-[10px] font-mono tracking-wider uppercase text-zinc-500 dark:border-white/10 dark:text-zinc-400">
          <div className="flex items-center gap-2">
            <span className="inline-block h-1.5 w-1.5 rounded-full bg-emerald-500 animate-pulse" />
            <span>{apiHostLabel}</span>
            {latency !== null && <span>• {latency}ms</span>}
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