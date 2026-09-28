"use client";

export default function TypingIndicator() {
  return (
    <div className="flex w-full justify-start py-2">
      <div className="flex max-w-[85%] items-start gap-2.5">
        {/* 🤖 Mini Robot Avatar */}
        <div className="relative mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border border-black bg-white shadow-[2px_2px_0px_0px_rgba(0,0,0,1)] dark:border-white dark:bg-black dark:shadow-[2px_2px_0px_0px_rgba(255,255,255,1)]">
          <div className="flex flex-col items-center">
            {/* Top scanning visor with pulse */}
            <span className="h-1 w-2.5 animate-pulse rounded-xs bg-black dark:bg-white" />
            <div className="mt-0.5 flex gap-0.5">
              <span className="h-1 w-1 rounded-xs bg-black dark:bg-white" />
              <span className="h-1 w-1 rounded-xs bg-black dark:bg-white" />
            </div>
          </div>
        </div>

        {/* 📟 Terminal Processing Box */}
        <div className="flex items-center gap-2.5 rounded-xl border-2 border-black bg-white px-3.5 py-2 font-mono text-xs shadow-[3px_3px_0px_0px_rgba(0,0,0,1)] dark:border-white dark:bg-zinc-950 dark:shadow-[3px_3px_0px_0px_rgba(255,255,255,1)]">
          {/* Signal Indicator & Tag */}
          <div className="flex items-center gap-1.5 font-bold tracking-wider text-black uppercase dark:text-white">
            <span className="h-1.5 w-1.5 animate-ping rounded-full bg-emerald-500" />
            <span>PROCESSING</span>
          </div>

          <span className="text-zinc-300 dark:text-zinc-700">•</span>

          {/* Stepped Pixel Quant Blocks */}
          <div className="flex items-center gap-1">
            <span className="h-2 w-1.5 animate-bounce rounded-xs bg-black [animation-delay:-0.3s] dark:bg-white" />
            <span className="h-2 w-1.5 animate-bounce rounded-xs bg-black [animation-delay:-0.15s] dark:bg-white" />
            <span className="h-2 w-1.5 animate-bounce rounded-xs bg-black dark:bg-white" />
          </div>
        </div>
      </div>
    </div>
  );
}