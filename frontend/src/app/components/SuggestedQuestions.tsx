"use client";

interface SuggestedQuestionsProps {
  onSelect: (question: string) => void;
}

const QUESTIONS = [
  { id: "01", query: "What projects has Mastewal built?", tag: "PORTFOLIO" },
  { id: "02", query: "What technologies does he use?", tag: "STACK" },
  { id: "03", query: "What is he studying?", tag: "BACKGROUND" },
  { id: "04", query: "Can I hire him?", tag: "INQUIRY" },
];

export default function SuggestedQuestions({
  onSelect,
}: SuggestedQuestionsProps) {
  return (
    <div className="flex flex-col gap-2 px-2 pb-2">
      {/* 🏷️ Header Tag */}
      <div className="flex items-center gap-1.5 font-mono text-[10px] font-bold tracking-widest text-zinc-400 uppercase dark:text-zinc-500">
        <span className="text-black dark:text-white">&gt;&gt;</span>
        <span>QUICK_DISPATCH_PROMPTS</span>
      </div>

      {/* ⚡ Command Chips Grid */}
      <div className="flex flex-wrap gap-2">
        {QUESTIONS.map((item) => (
          <button
            key={item.id}
            type="button"
            onClick={() => onSelect(item.query)}
            className="group flex items-center gap-2 rounded-lg border-2 border-black bg-white px-2.5 py-1.5 font-mono text-xs text-black shadow-[2px_2px_0px_0px_rgba(0,0,0,1)] transition-all hover:translate-x-0.5 hover:translate-y-0.5 hover:bg-black hover:text-white hover:shadow-none active:scale-[0.98] dark:border-white dark:bg-zinc-950 dark:text-white dark:shadow-[2px_2px_0px_0px_rgba(255,255,255,1)] dark:hover:bg-white dark:hover:text-black"
          >
            {/* Number Index */}
            <span className="text-[10px] font-bold text-zinc-400 transition-colors group-hover:text-zinc-300 dark:text-zinc-600 dark:group-hover:text-zinc-600">
              [{item.id}]
            </span>

            {/* Prompt Text */}
            <span className="font-medium tracking-tight">
              {item.query}
            </span>

            {/* Arrow Dispatch Cue */}
            <span className="text-[11px] font-bold opacity-60 transition-all group-hover:translate-x-0.5 group-hover:opacity-100">
              ↳
            </span>
          </button>
        ))}
      </div>
    </div>
  );
}