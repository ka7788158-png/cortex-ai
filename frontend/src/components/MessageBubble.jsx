import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Code2, Search, FileText, Palette, Bot } from "lucide-react";

const AGENT_BADGES = {
  coding: {
    label: "Coding Agent",
    icon: Code2,
    classes: "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
  },
  research: {
    label: "Research Agent",
    icon: Search,
    classes: "bg-sky-500/10 text-sky-400 border-sky-500/30",
  },
  document: {
    label: "Document Agent",
    icon: FileText,
    classes: "bg-amber-500/10 text-amber-400 border-amber-500/30",
  },
  visual: {
    label: "Visual Agent",
    icon: Palette,
    classes: "bg-purple-500/10 text-purple-400 border-purple-500/30",
  },
};

export default function MessageBubble({ message }) {
  const isUser = message.role === "user";

  if (isUser) {
    return (
      <div className="flex justify-end">
        <div className="max-w-2xl rounded-2xl rounded-br-sm bg-indigo-600 text-white px-4 py-3 text-sm leading-relaxed shadow-sm whitespace-pre-wrap">
          {message.content}
        </div>
      </div>
    );
  }

  const badge = AGENT_BADGES[message.agent_type] || {
    label: "Cortex Assistant",
    icon: Bot,
    classes: "bg-zinc-800 text-zinc-300 border-zinc-700",
  };
  const BadgeIcon = badge.icon;

  return (
    <div className="flex justify-start">
      <div className="max-w-3xl w-full rounded-2xl bg-zinc-900/90 border border-zinc-800 px-5 py-4 shadow-sm">
        {/* Specialist Agent Badge */}
        <div className="mb-2.5 flex items-center gap-2">
          <span
            className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-medium border ${badge.classes}`}
          >
            <BadgeIcon className="w-3.5 h-3.5" />
            {badge.label}
          </span>
        </div>

        {/* Rendered Markdown Content */}
        <div className="prose prose-invert prose-sm max-w-none text-zinc-200 leading-relaxed prose-pre:bg-zinc-950 prose-pre:border prose-pre:border-zinc-800 prose-pre:rounded-xl prose-code:text-indigo-300">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {message.content}
          </ReactMarkdown>
        </div>
      </div>
    </div>
  );
}
