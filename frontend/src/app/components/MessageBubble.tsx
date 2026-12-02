"use client";

import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

type Role = "user" | "assistant";

interface MessageBubbleProps {
  role: Role;
  content: string;
}

export default function MessageBubble({ role, content }: MessageBubbleProps) {
  const isUser = role === "user";
  const [copied, setCopied] = useState(false);
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    return () => {
      if (timerRef.current) clearTimeout(timerRef.current);
    };
  }, []);

  async function handleCopy() {
    try {
      await navigator.clipboard?.writeText(content);
      setCopied(true);
      if (timerRef.current) clearTimeout(timerRef.current);
      timerRef.current = setTimeout(() => setCopied(false), 2000);
    } catch {
      // Ignore clipboard permission errors
    }
  }

  /* 👤 USER MESSAGE: High-contrast Command Query */
  if (isUser) {
    return (
      <div className="flex w-full justify-end py-1.5">
        <div className="flex max-w-[85%] flex-col items-end gap-1 sm:max-w-[75%]">
          {/* Metadata Tag */}
          <div className="flex items-center gap-1.5 font-mono text-[10px] text-zinc-400 dark:text-zinc-500">
            <span>YOU</span>
            <span>•</span>
            <span>EXEC</span>
          </div>

          {/* Bubble */}
          <div className="rounded-xl border-2 border-black bg-black px-4 py-2.5 font-sans text-sm font-medium leading-relaxed text-white shadow-[3px_3px_0px_0px_rgba(0,0,0,1)] dark:border-white dark:bg-white dark:text-black dark:shadow-[3px_3px_0px_0px_rgba(255,255,255,1)]">
            {content}
          </div>
        </div>
      </div>
    );
  }

  /* 🤖 ASSISTANT MESSAGE: Terminal Output Card */
  return (
    <div className="flex w-full justify-start py-2">
      <div className="flex max-w-[92%] items-start gap-2.5 sm:max-w-[85%]">
        {/* Robot Mini Avatar */}
        <div className="relative mt-1 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border border-black bg-white shadow-[2px_2px_0px_0px_rgba(0,0,0,1)] dark:border-white dark:bg-black dark:shadow-[2px_2px_0px_0px_rgba(255,255,255,1)]">
          <div className="flex flex-col items-center">
            {/* Robot Eye Visor */}
            <span className="h-1 w-2.5 rounded-xs bg-black dark:bg-white" />
            <div className="mt-0.5 flex gap-0.5">
              <span className="h-1 w-1 rounded-xs bg-black dark:bg-white" />
              <span className="h-1 w-1 rounded-xs bg-black dark:bg-white" />
            </div>
          </div>
        </div>

        {/* Message Container */}
        <div className="group relative flex-1 rounded-xl border-2 border-black bg-white p-3.5 shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] transition-all dark:border-white dark:bg-zinc-950 dark:shadow-[4px_4px_0px_0px_rgba(255,255,255,1)]">
          {/* Header Bar within response */}
          <div className="mb-2 flex items-center justify-between border-b border-dashed border-black/15 pb-1.5 dark:border-white/15">
            <div className="flex items-center gap-1.5 font-mono text-[10px] font-bold tracking-wider text-black uppercase dark:text-white">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-500 animate-pulse" />
              <span>CORE RESP</span>
            </div>

            {/* Quick Copy Action */}
            <button
              type="button"
              onClick={handleCopy}
              className="flex items-center gap-1 font-mono text-[10px] text-zinc-500 transition-colors hover:text-black dark:text-zinc-400 dark:hover:text-white"
            >
              {copied ? (
                <>
                  <svg className="h-3 w-3 text-emerald-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                    <polyline points="20 6 9 17 4 12" />
                  </svg>
                  <span className="text-emerald-500">COPIED</span>
                </>
              ) : (
                <>
                  <svg className="h-3 w-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <rect x="9" y="9" width="13" height="13" rx="2" ry="2" />
                    <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" />
                  </svg>
                  <span>COPY</span>
                </>
              )}
            </button>
          </div>

          {/* Rendered Markdown Body */}
          <div className="prose prose-sm max-w-none text-zinc-900 dark:text-zinc-100 prose-p:my-1.5 prose-p:leading-relaxed prose-headings:font-mono prose-headings:font-bold prose-headings:text-black dark:prose-headings:text-white prose-ul:my-2 prose-ol:my-2 prose-li:my-0.5 prose-strong:font-bold prose-strong:text-black dark:prose-strong:text-white prose-blockquote:border-l-2 prose-blockquote:border-black dark:prose-blockquote:border-white prose-blockquote:font-mono prose-blockquote:text-xs">
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={{
                code({ className, children, ...props }) {
                  const isBlock = Boolean(className);
                  return !isBlock ? (
                    <code
                      className="rounded border border-black/20 bg-zinc-100 px-1 py-0.5 font-mono text-[12px] font-semibold text-black dark:border-white/20 dark:bg-zinc-800 dark:text-white"
                      {...props}
                    >
                      {children}
                    </code>
                  ) : (
                    <div className="my-2 overflow-hidden rounded-lg border border-black bg-zinc-950 p-2.5 font-mono text-xs text-white dark:border-white/40">
                      <pre className="overflow-x-auto">
                        <code className={className} {...props}>
                          {children}
                        </code>
                      </pre>
                    </div>
                  );
                },
              }}
            >
              {content}
            </ReactMarkdown>
          </div>
        </div>
      </div>
    </div>
  );
}