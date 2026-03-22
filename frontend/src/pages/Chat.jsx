import { useState, useRef, useEffect } from "react";
import { chatNava } from "../api";

export default function Chat({ userId }) {
  const [msgs, setMsgs] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const endRef = useRef(null);

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: "smooth" }); }, [msgs]);

  const send = async () => {
    if (!input.trim() || loading) return;
    const q = input.trim();
    setInput("");
    setMsgs((m) => [...m, { role: "user", text: q }]);
    setLoading(true);
    try {
      const res = await chatNava(userId, q);
      setMsgs((m) => [...m, { role: "ai", text: res.data.answer, phase: res.data.phase, day: res.data.cycle_day }]);
    } catch {
      setMsgs((m) => [...m, { role: "ai", text: "Something went wrong. Try again." }]);
    }
    setLoading(false);
  };

  const suggestions = [
    "What foods help with cramps?",
    "Best exercises for follicular phase?",
    "How much protein do I need?",
    "Why am I so tired before my period?",
  ];

  return (
    <div className="flex flex-col h-[calc(100vh-8rem)] pt-4">
      <h2 className="text-xl font-bold mb-4">💬 Ask Nava</h2>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto space-y-4 pb-4">
        {msgs.length === 0 && (
          <div className="text-center py-12">
            <div className="text-4xl mb-3">🌙</div>
            <p className="text-gray-400 mb-6">Ask me anything about your cycle, nutrition, or workouts.</p>
            <div className="flex flex-wrap gap-2 justify-center">
              {suggestions.map((s) => (
                <button key={s} onClick={() => { setInput(s); }}
                  className="px-4 py-2 rounded-full bg-white/5 text-sm text-gray-400 hover:bg-white/10 hover:text-gray-200 transition">
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {msgs.map((m, i) => (
          <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
            <div className={`max-w-[80%] rounded-2xl px-4 py-3 ${
              m.role === "user"
                ? "bg-violet-500 text-white rounded-br-sm"
                : "bg-white/[0.05] text-gray-200 rounded-bl-sm border border-white/[0.06]"
            }`}>
              <p className="text-sm whitespace-pre-wrap">{m.text}</p>
              {m.phase && (
                <p className="text-xs opacity-50 mt-1">Day {m.day} · {m.phase} phase</p>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex justify-start">
            <div className="bg-white/[0.05] rounded-2xl px-4 py-3 rounded-bl-sm border border-white/[0.06]">
              <div className="flex gap-1">
                <div className="w-2 h-2 rounded-full bg-violet-400 animate-bounce" style={{ animationDelay: "0ms" }} />
                <div className="w-2 h-2 rounded-full bg-violet-400 animate-bounce" style={{ animationDelay: "150ms" }} />
                <div className="w-2 h-2 rounded-full bg-violet-400 animate-bounce" style={{ animationDelay: "300ms" }} />
              </div>
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      {/* Input */}
      <div className="flex gap-3 pt-3 border-t border-white/5">
        <input value={input} onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && send()}
          placeholder="Ask about your cycle, nutrition, workouts..."
          className="flex-1 bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-white placeholder-gray-600 focus:outline-none focus:ring-2 focus:ring-violet-500/50"
        />
        <button onClick={send} disabled={!input.trim() || loading}
          className="px-5 py-3 rounded-xl bg-violet-500 text-white font-semibold hover:bg-violet-400 transition disabled:opacity-30">
          Send
        </button>
      </div>
    </div>
  );
}