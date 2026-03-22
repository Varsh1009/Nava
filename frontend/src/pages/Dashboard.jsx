import { useState, useEffect } from "react";
import { getCycleDashboard, logPeriod } from "../api";

const PHASE_STYLES = {
  Menstrual:  { bg: "from-red-900 to-red-700",   ring: "ring-red-500/30",   dot: "bg-red-400",    text: "text-red-300" },
  Follicular: { bg: "from-emerald-900 to-emerald-700", ring: "ring-emerald-500/30", dot: "bg-emerald-400", text: "text-emerald-300" },
  Ovulatory:  { bg: "from-amber-900 to-amber-700", ring: "ring-amber-500/30", dot: "bg-amber-400",  text: "text-amber-300" },
  Luteal:     { bg: "from-indigo-900 to-indigo-700", ring: "ring-indigo-500/30", dot: "bg-indigo-400", text: "text-indigo-300" },
};
const PHASE_BG = { Menstrual: "bg-red-500/20", Follicular: "bg-emerald-500/20", Ovulatory: "bg-amber-500/20", Luteal: "bg-indigo-500/20" };

export default function Dashboard({ userId }) {
  const [data, setData] = useState(null);
  const [showLogPeriod, setShowLogPeriod] = useState(false);
  const [newDate, setNewDate] = useState("");
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    const res = await getCycleDashboard(userId);
    setData(res.data);
    setLoading(false);
  };
  useEffect(() => { load(); }, [userId]);

  const handleLogPeriod = async () => {
    if (!newDate) return;
    await logPeriod(userId, newDate);
    setNewDate("");
    setShowLogPeriod(false);
    load();
  };

  if (loading) return <div className="flex items-center justify-center h-96 text-gray-500">Loading...</div>;
  if (!data?.cycle?.phase) return (
    <div className="text-center py-20">
      <p className="text-gray-400 mb-4">Log your first period to get started.</p>
      <button onClick={() => setShowLogPeriod(true)} className="bg-violet-500 text-white px-6 py-3 rounded-xl font-semibold">Log period</button>
    </div>
  );

  const { cycle, streaks, today, user } = data;
  const ph = cycle.phase;
  const st = PHASE_STYLES[ph.name] || PHASE_STYLES.Menstrual;

  return (
    <div className="space-y-6 pt-6">
      {/* Phase banner */}
      <div className={`bg-gradient-to-br ${st.bg} rounded-2xl p-6 text-center relative overflow-hidden`}>
        <div className="text-4xl mb-1">{ph.emoji}</div>
        <h1 className="text-3xl font-extrabold text-white">{ph.name} Phase</h1>
        <p className="text-white/60 text-sm mt-1">{ph.vibe}</p>
        <div className="text-6xl font-black text-white mt-3">{cycle.cycle_day}</div>
        <div className="text-xs text-white/40 uppercase tracking-widest">Day of your cycle</div>

        {cycle.prediction && (
          <div className="mt-4 inline-block bg-black/20 rounded-full px-4 py-1.5 text-sm text-white/70">
            Next period in ~{cycle.prediction.days_until} days ({cycle.prediction.next_period})
          </div>
        )}
      </div>

      {/* Phase timeline */}
      <div className="flex gap-1 h-2.5 rounded-full overflow-hidden">
        {["Menstrual","Follicular","Ovulatory","Luteal"].map((p) => {
          const isActive = p === ph.name;
          return (
            <div key={p} className={`flex-1 ${PHASE_BG[p]} ${isActive ? "ring-2 ring-white/50 rounded-sm z-10" : ""}`} />
          );
        })}
      </div>
      <div className="flex justify-between text-xs text-gray-600 -mt-4">
        <span>🔴 Menstrual</span><span>🌱 Follicular</span><span>✨ Ovulatory</span><span>🌙 Luteal</span>
      </div>

      {/* Cycle calendar */}
      <div>
        <h3 className="text-sm font-semibold text-gray-400 mb-3">This cycle</h3>
        <div className="grid grid-cols-7 gap-1.5">
          {["M","T","W","T","F","S","S"].map((d, i) => (
            <div key={i} className="text-center text-xs text-gray-600 pb-1">{d}</div>
          ))}
          {/* Pad to weekday */}
          {cycle.calendar.length > 0 && Array(new Date(cycle.calendar[0].date).getDay() === 0 ? 6 : new Date(cycle.calendar[0].date).getDay() - 1)
            .fill(null).map((_, i) => <div key={`pad-${i}`} />)}
          {cycle.calendar.map((d, i) => (
            <div key={i} className={`aspect-square rounded-lg flex flex-col items-center justify-center text-xs
              ${PHASE_BG[d.phase]} ${d.is_today ? "ring-2 ring-white font-bold" : "opacity-70"}`}>
              <span className="font-semibold">{d.day}</span>
              <span className="text-[10px] opacity-50">{new Date(d.date).getDate()}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Metric cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        {[
          { icon: "💧", val: `${today.water_ml}ml`, label: "Water", sub: `${streaks.water_streak}d streak` },
          { icon: today.workout_done ? "✅" : "⬜", val: today.workout_done ? "Done" : "Pending", label: "Workout", sub: `${streaks.workout_streak}d streak` },
          { icon: "😴", val: `${today.sleep_hours}h`, label: "Sleep" },
          { icon: "⚡", val: `${today.energy}/10`, label: "Energy" },
        ].map((m, i) => (
          <div key={i} className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-4 text-center">
            <div className="text-2xl">{m.icon}</div>
            <div className="text-lg font-bold mt-1">{m.val}</div>
            <div className="text-xs text-gray-500">{m.label}</div>
            {m.sub && <div className="text-xs text-violet-400 mt-0.5">{m.sub}</div>}
          </div>
        ))}
      </div>

      {/* Cycle stats */}
      {cycle.stats && (
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-5">
          <h3 className="text-sm font-semibold text-gray-400 mb-3">Cycle insights</h3>
          <div className="grid grid-cols-4 gap-4 text-center">
            <div>
              <div className="text-2xl font-bold text-violet-400">{cycle.stats.avg_length}</div>
              <div className="text-xs text-gray-500">Avg days</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-violet-400">{cycle.stats.shortest}–{cycle.stats.longest}</div>
              <div className="text-xs text-gray-500">Range</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-violet-400">{cycle.stats.total_logged}</div>
              <div className="text-xs text-gray-500">Periods</div>
            </div>
            <div>
              <div className={`text-lg font-bold ${cycle.stats.regularity.includes("regular") ? "text-emerald-400" : "text-amber-400"}`}>
                {cycle.stats.regularity}
              </div>
              <div className="text-xs text-gray-500">Pattern</div>
            </div>
          </div>

          {cycle.stats.lengths.length > 0 && (
            <div className="mt-4 flex items-end gap-1 h-16">
              {cycle.stats.lengths.map((l, i) => {
                const pct = ((l - 20) / 20) * 100;
                const isOff = Math.abs(l - cycle.stats.avg_length) > 5;
                return (
                  <div key={i} className="flex-1 flex flex-col items-center gap-1">
                    <div className={`w-full rounded-t ${isOff ? "bg-amber-500/40" : "bg-violet-500/40"}`}
                      style={{ height: `${Math.max(10, pct)}%` }} />
                    <span className="text-[10px] text-gray-600">{l}</span>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* Log period button */}
      <button onClick={() => setShowLogPeriod(!showLogPeriod)}
        className="w-full py-3 rounded-xl border border-red-500/30 text-red-400 font-medium hover:bg-red-500/10 transition">
        🩸 Log new period
      </button>
      {showLogPeriod && (
        <div className="flex gap-3 -mt-3">
          <input type="date" value={newDate} onChange={(e) => setNewDate(e.target.value)}
            className="flex-1 bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-white" />
          <button onClick={handleLogPeriod}
            className="px-6 py-3 rounded-xl bg-red-500 text-white font-semibold hover:bg-red-400">Save</button>
        </div>
      )}
    </div>
  );
}