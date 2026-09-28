"use client";

import React from "react";

export interface ChatHeaderProps {
  onReset?: () => void;
  onOpenSettings?: () => void;
  activeModel?: string;
}

export default function ChatHeader({
  onReset,
  onOpenSettings,
  activeModel = "Mastewal Core 4.5",
}: ChatHeaderProps) {
  return (
    <header className="sticky top-0 z-30 flex h-16 w-full items-center justify-between border-b border-black/10 bg-white px-4 transition-colors duration-200 sm:px-6 dark:border-white/10 dark:bg-black">
      {/* 🚀 Embedded CSS Keyframes so animation works instantly with zero config */}
      <style>{`
        @keyframes patrolTrack {
          0% {
            transform: translateX(0px) scaleX(1);
          }
          48% {
            transform: translateX(62px) scaleX(1);
          }
          50% {
            transform: translateX(62px) scaleX(-1);
          }
          98% {
            transform: translateX(0px) scaleX(-1);
          }
          100% {
            transform: translateX(0px) scaleX(1);
          }
        }

        @keyframes robotBob {
          0%, 100% {
            transform: translateY(0px);
          }
          50% {
            transform: translateY(-2px);
          }
        }

        @keyframes legSwingLeft {
          0%, 100% {
            transform: rotate(-18deg) translateY(-1px);
          }
          50% {
            transform: rotate(18deg) translateY(0px);
          }
        }

        @keyframes legSwingRight {
          0%, 100% {
            transform: rotate(18deg) translateY(0px);
          }
          50% {
            transform: rotate(-18deg) translateY(-1px);
          }
        }

        .robot-patrol-walker {
          animation: patrolTrack 6s ease-in-out infinite;
          transform-origin: center center;
        }

        .robot-bobbing {
          animation: robotBob 0.35s ease-in-out infinite;
        }

        .robot-leg-left {
          animation: legSwingLeft 0.35s ease-in-out infinite;
          transform-origin: top center;
        }

        .robot-leg-right {
          animation: legSwingRight 0.35s ease-in-out infinite;
          transform-origin: top center;
        }
      `}</style>

      {/* 🤖 Left Area: Robot Runway & Brand Identity */}
      <div className="flex min-w-0 items-center gap-3">
        {/* Walking Runway */}
        <div className="relative flex h-11 w-24 shrink-0 items-end overflow-hidden rounded-lg border border-black/15 bg-zinc-100 p-1.5 dark:border-white/15 dark:bg-zinc-950">
          {/* Floor line */}
          <div className="absolute inset-x-0 bottom-1 border-b border-dashed border-black/20 dark:border-white/20" />

          {/* The Walking Bot */}
          <div className="robot-patrol-walker relative z-10 flex flex-col items-center">
            {/* Body + Head (Bobs up and down while stepping) */}
            <div className="robot-bobbing flex flex-col items-center">
              {/* Antenna */}
              <div className="flex flex-col items-center">
                <span className="h-1 w-1 rounded-full bg-black dark:bg-white" />
                <span className="h-1 w-0.5 bg-black dark:bg-white" />
              </div>

              {/* Head & Glowing Visor */}
              <div className="relative flex h-3 w-4 items-center justify-center rounded-[2px] bg-black dark:bg-white">
                {/* Horizontal scanning eye */}
                <span className="h-1 w-2.5 rounded-full bg-white dark:bg-black" />
              </div>

              {/* Torso */}
              <div className="mt-0.5 flex h-3 w-5 items-center justify-center rounded-[2px] border border-black bg-white dark:border-white dark:bg-black">
                {/* Core chest light */}
                <span className="h-1 w-1 rounded-sm bg-black dark:bg-white" />
              </div>
            </div>

            {/* Walking Legs */}
            <div className="flex w-3.5 justify-between">
              <span className="robot-leg-left h-2.5 w-1 rounded-b-[1px] bg-black dark:bg-white" />
              <span className="robot-leg-right h-2.5 w-1 rounded-b-[1px] bg-black dark:bg-white" />
            </div>
          </div>
        </div>

        {/* Title + Status Info */}
        <div className="flex flex-col">
          <div className="flex items-center gap-2">
            <span className="truncate text-sm font-bold tracking-tight text-black dark:text-white">
              Ask Mastewal
            </span>
            <span className="rounded border border-black px-1 py-0.2 text-[9px] font-extrabold uppercase text-black dark:border-white dark:text-white">
              AI
            </span>
          </div>

          <div className="flex items-center gap-2 text-[11px] text-zinc-600 dark:text-zinc-400">
            <span className="flex items-center gap-1.5">
              <span className="h-1.5 w-1.5 rounded-full bg-black dark:bg-white" />
              <span className="font-medium">Active</span>
            </span>
            <span>•</span>
            <span className="truncate">{activeModel}</span>
          </div>
        </div>
      </div>

      {/* ⚙️ Right Area: Minimal Black & White Buttons */}
      <div className="flex items-center gap-2">
        {onOpenSettings && (
          <button
            type="button"
            onClick={onOpenSettings}
            aria-label="Settings"
            className="flex h-9 w-9 items-center justify-center rounded-lg border border-black/10 bg-transparent text-black transition-colors hover:border-black hover:bg-black hover:text-white dark:border-white/10 dark:text-white dark:hover:border-white dark:hover:bg-white dark:hover:text-black"
          >
            <svg
              className="h-4 w-4"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2.2"
              strokeLinecap="round"
              strokeLinejoin="round"
              aria-hidden="true"
            >
              <circle cx="12" cy="12" r="3" />
              <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z" />
            </svg>
          </button>
        )}

        {onReset && (
          <button
            type="button"
            onClick={onReset}
            aria-label="New chat"
            className="flex h-9 items-center gap-1.5 rounded-lg border-2 border-black bg-white px-3.5 py-1 text-xs font-bold text-black transition-all hover:bg-black hover:text-white dark:border-white dark:bg-black dark:text-white dark:hover:bg-white dark:hover:text-black"
          >
            <svg
              className="h-3.5 w-3.5"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2.5"
              strokeLinecap="round"
              strokeLinejoin="round"
              aria-hidden="true"
            >
              <path d="M12 5v14M5 12h14" />
            </svg>
            <span>New Chat</span>
          </button>
        )}
      </div>
    </header>
  );
}