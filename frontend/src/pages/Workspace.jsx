import { useEffect, useRef, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import {
  Send,
  Sparkles,
  Code2,
  Search,
  FileText,
  Palette,
  Loader2,
} from "lucide-react";
import { logoutUser } from "../redux/slices/authSlice";
import {
  fetchConversations,
  fetchMessages,
  sendAgentPrompt,
  deleteConversation,
  startNewChat,
  setAgentMode,
  addOptimisticUserMessage,
} from "../redux/slices/chatSlice";
import Sidebar from "../components/sidebar.jsx";
import MessageBubble from "../components/MessageBubble.jsx";

const MODES = [
  { id: "auto", label: "Auto Router", icon: Sparkles },
  { id: "coding", label: "Coding", icon: Code2 },
  { id: "research", label: "Research", icon: Search },
  { id: "document", label: "Document", icon: FileText },
  { id: "visual", label: "Visual", icon: Palette },
];

const STARTER_PROMPTS = [
  {
    title: "Coding Agent",
    text: "Implement an LRU Cache in Python with O(1) get and put operations.",
  },
  {
    title: "Research Agent",
    text: "Compare Redis vs MongoDB for session storage and real-time caching.",
  },
  {
    title: "Document Agent",
    text: "Write a concise PRD for a multi-agent AI customer support platform.",
  },
  {
    title: "Visual Agent",
    text: "Create a Mermaid sequence diagram for OAuth login with HttpOnly cookies.",
  },
];

export default function Workspace() {
  const dispatch = useDispatch();
  const { user } = useSelector((state) => state.auth);
  const {
    conversations,
    activeConversationId,
    messages,
    mode,
    loadingMessages,
    sending,
    error,
  } = useSelector((state) => state.chat);

  const [input, setInput] = useState("");
  const bottomRef = useRef(null);

  useEffect(() => {
    dispatch(fetchConversations());
  }, [dispatch]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  const handleSend = (promptText = input) => {
    const trimmed = promptText.trim();
    if (!trimmed || sending) return;

    setInput("");
    dispatch(addOptimisticUserMessage(trimmed));
    dispatch(
      sendAgentPrompt({
        prompt: trimmed,
        conversationId: activeConversationId,
        mode,
      })
    );
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="flex h-screen bg-zinc-950 text-zinc-100 overflow-hidden">
      {/* Left Sidebar */}
      <Sidebar
        user={user}
        conversations={conversations}
        activeConversationId={activeConversationId}
        onNewChat={() => dispatch(startNewChat())}
        onSelectChat={(id) => dispatch(fetchMessages(id))}
        onDeleteChat={(id) => dispatch(deleteConversation(id))}
        onLogout={() => dispatch(logoutUser())}
      />

      {/* Main Chat Area */}
      <main className="flex-1 flex flex-col h-screen bg-zinc-900/40">
        {/* Top Bar: Mode Pills */}
        <header className="px-6 py-3 border-b border-zinc-800/80 flex items-center justify-between bg-zinc-950/50 backdrop-blur">
          <div className="flex items-center gap-1.5 flex-wrap">
            {MODES.map((m) => {
              const Icon = m.icon;
              const active = mode === m.id;
              return (
                <button
                  key={m.id}
                  onClick={() => dispatch(setAgentMode(m.id))}
                  className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium transition border ${
                    active
                      ? "bg-indigo-600/20 text-indigo-300 border-indigo-500/50"
                      : "bg-zinc-900/70 text-zinc-400 border-zinc-800 hover:text-zinc-200"
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  {m.label}
                </button>
              );
            })}
          </div>
          <span className="text-xs text-zinc-500 hidden sm:inline">
            LangGraph Orchestrator • v1
          </span>
        </header>

        {/* Messages Feed */}
        <div className="flex-1 overflow-y-auto px-4 sm:px-8 py-6">
          <div className="max-w-3xl mx-auto space-y-6">
            {loadingMessages ? (
              <div className="flex items-center justify-center py-20 text-zinc-400 gap-2 text-sm">
                <Loader2 className="w-4 h-4 animate-spin" />
                Loading conversation...
              </div>
            ) : messages.length === 0 ? (
              <div className="py-12 text-center space-y-8">
                <div className="space-y-2">
                  <h1 className="text-2xl font-bold text-white">
                    What shall we build today, {user?.name?.split(" ")[0]}?
                  </h1>
                  <p className="text-sm text-zinc-400">
                    Choose a specialist agent or leave <span className="text-indigo-400">Auto Router</span> on to delegate automatically.
                  </p>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-left">
                  {STARTER_PROMPTS.map((item) => (
                    <button
                      key={item.title}
                      onClick={() => handleSend(item.text)}
                      className="p-4 rounded-2xl bg-zinc-900/80 hover:bg-zinc-800/80 border border-zinc-800 hover:border-indigo-500/40 transition group"
                    >
                      <p className="text-xs font-semibold text-indigo-400 mb-1">
                        {item.title}
                      </p>
                      <p className="text-xs text-zinc-300 group-hover:text-white line-clamp-2">
                        {item.text}
                      </p>
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              messages.map((msg) => <MessageBubble key={msg.id} message={msg} />)
            )}

            {sending && (
              <div className="flex items-center gap-2.5 text-xs text-indigo-400 px-2">
                <Loader2 className="w-4 h-4 animate-spin" />
                Routing & executing specialist agent...
              </div>
            )}

            {error && (
              <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-xs text-red-400">
                {error}
              </div>
            )}

            <div ref={bottomRef} />
          </div>
        </div>

        {/* Prompt Input Composer */}
        <div className="p-4 border-t border-zinc-800/80 bg-zinc-950/60">
          <div className="max-w-3xl mx-auto flex items-end gap-2 bg-zinc-900 border border-zinc-800 focus-within:border-indigo-500/60 rounded-2xl p-2 shadow-lg">
            <textarea
              rows={1}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask Cortex AI anything... (Enter to send, Shift+Enter for new line)"
              className="flex-1 bg-transparent resize-none px-3 py-2 text-sm text-white placeholder-zinc-500 focus:outline-none max-h-36"
            />
            <button
              onClick={() => handleSend()}
              disabled={!input.trim() || sending}
              className="p-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-40 disabled:hover:bg-indigo-600 text-white transition"
            >
              <Send className="w-4 h-4" />
            </button>
          </div>
        </div>
      </main>
    </div>
  );
}
