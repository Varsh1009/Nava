import { useState, useEffect } from "react";
import { getCycleDashboard, saveDailyLog, dailyCheckin } from "../api";

const MOODS = ["Great","Good","Okay","Low","Irritable","Anxious","Crampy"];
const SUPPS = [
  { key: "magnesium", label: "Magnesium", icon: "💊" },
  { key: "iron", label: "Iron", icon: "🩸" },
  { key: "b12", label: "B12", icon: "💉" },
  { key: "vitamin_d", label: "Vitamin D", icon: "☀️" },
];

export default function Tracker({ userId }) {
  const [log, setLog] = useState({ water_ml: 0, workout_done: false, workout_notes: "", energy: 5, mood: "", sleep_hours: 0, supplements: {} });
  const [feedback, setFeedback] = useState("");
  const [fbLoading, setFbLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const today = new Date().toISOString().split("T")[0];

  useEffect(() => {
    getCycleDashboard(userId).then((r) => {
      if (r.data.today) setLog((l) => ({ ...l, ...r.data.today }));
    });
  }, [userId]);

  const save = async (updates) => {
    const next = { ...log, ...updates };
    setLog(next);
    setSaving(true);
    await saveDailyLog(userId, today, next);
    setSaving(false);
  };

  const getFeedback = async () => {
    setFbLoading(true);
    const res = await dailyCheckin(userId);
    setFeedback(res.data.feedback);
    setFbLoading(false);
  };

  const waterPct = Math.min((log.water_ml / 2500) * 100, 100);

  return (
    <div className="space-y-6 pt-6">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-bold">📊 Daily tracker</h2>
        {saving && <span className="text-xs text-violet-400 animate-pulse">Saving...</span>}
      </div>

      {/* Water */}
      <div className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-5">
        <h3 className="text-sm font-semibold text-gray-400 mb-3">💧 Hydration</h3>
        <div className="flex items-center gap-4 mb-3">
          <button onClick={() => save({ water_ml: Math.max(0, log.water_ml - 250) })} className="w-10 h-10 rounded-full bg-white/5 text-xl hover:bg-white/10">−</button>
          <div className="flex-1 text-center">
            <div className="text-3xl font-bold">{log.water_ml}<span className="text-lg text-gray-500">ml</span></div>
          </div>
          <button onClick={() => save({ water_ml: log.water_ml + 250 })} className="w-10 h-10 rounded-full bg-violet-500/20 text-xl text-violet-300 hover:bg-violet-500/30">+</button>
        </div>
        <div className="h-3 bg-white/5 rounded-full overflow-hidden">
          <div className="h-full bg-gradient-to-r from-blue-500 to-cyan-400 rounded-full transition-all duration-500" style={{ width: `${waterPct}%` }} />
        </div>
        <div className="flex justify-between text-xs text-gray-600 mt-1">
          <span>0ml</span><span>2500ml goal</span>
        </div>
        {waterPct >= 100 && <p className="text-emerald-400 text-sm mt-2 text-center">🎉 Goal reached!</p>}
      </div>

      {/* Workout */}
      <div className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-5">
        <h3 className="text-sm font-semibold text-gray-400 mb-3">💪 Workout</h3>
        <button onClick={() => save({ workout_done: !log.workout_done })}
          className={`w-full py-3 rounded-xl font-medium transition ${log.workout_done ? "bg-emerald-500/20 text-emerald-300 border border-emerald-500/30" : "bg-white/5 text-gray-400 border border-white/10"}`}>
          {log.workout_done ? "✅ Completed" : "⬜ Mark as done"}
        </button>
        <textarea value={log.workout_notes} onChange={(e) => save({ workout_notes: e.target.value })} placeholder="Notes..."
          className="w-full mt-3 bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-white text-sm placeholder-gray-600 focus:outline-none resize-none h-20" />
      </div>

      {/* Supplements */}
      <div className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-5">
        <h3 className="text-sm font-semibold text-gray-400 mb-3">💊 Supplements</h3>
        <div className="grid grid-cols-2 gap-2">
          {SUPPS.map((s) => (
            <button key={s.key} onClick={() => save({ supplements: { ...log.supplements, [s.key]: !log.supplements?.[s.key] } })}
              className={`py-3 rounded-xl text-sm font-medium transition ${
                log.supplements?.[s.key] ? "bg-violet-500/20 text-violet-300 border border-violet-500/30" : "bg-white/5 text-gray-500 border border-white/10"
              }`}>
              {s.icon} {s.label}
            </button>
          ))}
        </div>
      </div>

      {/* Wellbeing */}
      <div className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-5 space-y-4">
        <h3 className="text-sm font-semibold text-gray-400">🧠 How are you feeling?</h3>

        <div>
          <label className="text-xs text-gray-500">Energy: {log.energy}/10</label>
          <input type="range" min="1" max="10" value={log.energy} onChange={(e) => save({ energy: +e.target.value })}
            className="w-full accent-violet-500" />
        </div>

        <div>
          <label className="text-xs text-gray-500 mb-2 block">Mood</label>
          <div className="flex flex-wrap gap-2">
            {MOODS.map((m) => (
              <button key={m} onClick={() => save({ mood: m })}
                className={`px-3 py-1.5 rounded-full text-sm transition ${log.mood === m ? "bg-violet-500 text-white" : "bg-white/5 text-gray-500 hover:bg-white/10"}`}>
                {m}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="text-xs text-gray-500">Sleep: {log.sleep_hours}h</label>
          <input type="range" min="0" max="14" step="0.5" value={log.sleep_hours} onChange={(e) => save({ sleep_hours: +e.target.value })}
            className="w-full accent-violet-500" />
        </div>
      </div>

      {/* AI feedback */}
      <button onClick={getFeedback} disabled={fbLoading}
        className="w-full py-3 rounded-xl bg-gradient-to-r from-violet-500 to-blue-500 text-white font-semibold hover:opacity-90 transition disabled:opacity-50">
        {fbLoading ? "Analyzing your day..." : "Get daily feedback from Nava"}
      </button>
      {feedback && (
        <div className="bg-violet-500/10 border border-violet-500/20 rounded-xl p-5">
          <p className="text-sm text-gray-200 whitespace-pre-wrap">{feedback}</p>
        </div>
      )}
    </div>
  );
}