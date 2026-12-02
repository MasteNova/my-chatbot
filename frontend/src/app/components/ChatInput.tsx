"use client";

import { useEffect, useRef, useState } from "react";

interface ChatInputProps {
  onSend: (text: string) => void;
  onStop?: () => void;
  disabled?: boolean;
  isGenerating?: boolean;
}

export default function ChatInput({
  onSend,
  onStop,
  disabled,
  isGenerating = false,
}: ChatInputProps) {
  const [text, setText] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // Auto-resize textarea height dynamically based on user input
  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 140)}px`;
  }, [text]);

  function handleSend() {
    const trimmed = text.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setText("");

    // Reset textarea height after sending
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  }

  const hasContent = text.trim().length > 0;

  return (
    <div className="relative w-full bg-white p-3 dark:bg-black sm:p-4">
      {/* 📟 Terminal Command Box */}
      <div className="group relative flex flex-col rounded-xl border-2 border-black bg-white transition-all focus-within:shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] dark:border-white dark:bg-black dark:focus-within:shadow-[4px_4px_0px_0px_rgba(255,255,255,1)]">
        {/* Input Row */}
        <div className="flex items-start gap-2.5 px-3 pt-3 pb-2">
          {/* Terminal Command Prompt Sign */}
          <span className="flex select-none items-center gap-0.5 pt-0.5 font-mono text-sm font-black text-black dark:text-white">
            <span>&gt;</span>
            <span className="inline-block h-3.5 w-1 animate-pulse bg-black dark:bg-white" />
          </span>

          {/* Dynamic Auto-Expanding Textarea */}
          <textarea
            ref={textareaRef}
            rows={1}
            value={text}
            onChange={(e) => setText(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Type a command or ask a question..."
            disabled={disabled}
            className="max-h-[140px] min-h-[24px] flex-1 resize-none bg-transparent font-mono text-sm text-black outline-none placeholder:text-zinc-400 disabled:cursor-not-allowed disabled:opacity-40 dark:text-white dark:placeholder:text-zinc-600"
          />

          {/* Mechanical Action Button: STOP while generating, SEND otherwise */}
          {isGenerating && onStop ? (
            <button
              type="button"
              onClick={onStop}
              aria-label="Stop generation"
              className="flex h-8 shrink-0 items-center gap-1.5 rounded-lg border border-red-600 bg-red-600 px-3 font-mono text-xs font-bold text-white shadow-none transition-all hover:bg-red-700 active:translate-x-0.5 active:translate-y-0.5 dark:border-red-500 dark:bg-red-500 dark:hover:bg-red-600"
            >
              <span className="h-2.5 w-2.5 rounded-xs bg-white" aria-hidden="true" />
              <span>STOP</span>
            </button>
          ) : (
            <button
              type="button"
              onClick={handleSend}
              disabled={disabled || !hasContent}
              aria-label="Execute prompt"
              className="flex h-8 shrink-0 items-center gap-1.5 rounded-lg border border-black bg-black px-3 font-mono text-xs font-bold text-white shadow-none transition-all hover:bg-zinc-800 active:translate-x-0.5 active:translate-y-0.5 disabled:pointer-events-none disabled:border-zinc-300 disabled:bg-zinc-200 disabled:text-zinc-400 dark:border-white dark:bg-white dark:text-black dark:hover:bg-zinc-200 dark:disabled:border-zinc-800 dark:disabled:bg-zinc-900 dark:disabled:text-zinc-600"
            >
              <span>SEND</span>
              <svg
                className="h-3 w-3 transition-transform group-hover:translate-x-0.5"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="3"
                strokeLinecap="round"
                strokeLinejoin="round"
                aria-hidden="true"
              >
                <path d="M5 12h14M12 5l7 7-7 7" />
              </svg>
            </button>
          )}
        </div>

        {/* 🎛️ Bottom Sub-bar: Hotkeys + Character Count */}
        <div className="flex items-center justify-between border-t border-dashed border-black/10 px-3 py-1.5 font-mono text-[10px] text-zinc-400 dark:border-white/10 dark:text-zinc-500">
          <div className="flex items-center gap-2">
            <span>
              <kbd className="rounded border border-black/20 bg-zinc-100 px-1 py-0.5 text-[9px] font-semibold text-black dark:border-white/20 dark:bg-zinc-900 dark:text-white">
                Enter ↵
              </kbd>{" "}
              execute
            </span>
            <span className="hidden sm:inline">•</span>
            <span className="hidden sm:inline">
              <kbd className="rounded border border-black/20 bg-zinc-100 px-1 py-0.5 text-[9px] font-semibold text-black dark:border-white/20 dark:bg-zinc-900 dark:text-white">
                Shift + Enter
              </kbd>{" "}
              line break
            </span>
          </div>

          {text.length > 0 && (
            <span className="font-semibold text-black dark:text-white">
              {text.length} chars
            </span>
          )}
        </div>
      </div>
    </div>
  );
}