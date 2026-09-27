interface ChatHeaderProps {
  onReset?: () => void;
}

export default function ChatHeader({ onReset }: ChatHeaderProps) {
  return (
    <header className="flex items-center gap-3 border-b border-zinc-200 bg-white px-4 py-3 dark:border-zinc-800 dark:bg-zinc-950">
      <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-zinc-900 text-lg text-white dark:bg-white dark:text-zinc-900">
        🤖
      </div>
      <div className="flex min-w-0 flex-1 flex-col">
        <h1 className="text-sm font-semibold leading-tight">Ask Mastewal</h1>
        <p className="truncate text-xs text-zinc-500">
          Ask me anything about Mastewal — his skills, projects, experience, and work.
        </p>
      </div>
      {onReset && (
        <button
          type="button"
          onClick={onReset}
          className="shrink-0 rounded-full border border-zinc-300 px-3 py-1.5 text-xs text-zinc-700 transition-colors hover:bg-zinc-100 dark:border-zinc-700 dark:text-zinc-300 dark:hover:bg-zinc-800"
        >
          New chat
        </button>
      )}
    </header>
  );
}