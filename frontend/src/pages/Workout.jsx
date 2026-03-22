import { useState, useEffect } from "react";
import { genWorkout, getCycleDashboard, getUser } from "../api";

export default function Workout({ userId }) {
  const [cycle, setCycle] = useState(null);
  const [user, setUser] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    getCycleDashboard(userId).then((r) => setCycle(r.data.cycle));
    getUser(userId).then((r) => setUser(r.data));
  }, [userId]);

  const generate = async () => {
    setLoading(true);
    const res = await genWorkout(userId);
    setResult(res.data);
    setLoading(false);
  };

  const phase = cycle?.phase;

  return (
    <div className="space-y-6 pt-6">
      <h2 className="text-xl font-bold">💪 Workout</h2>

      {phase && (
        <div className="grid grid-cols-3 gap-3">
          <div className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-4 text-center">
            <div className="text-2xl">{phase.emoji}</div>
            <div className="text-sm font-semibold">{phase.name}</div>
            <div className="text-xs text-gray-500">Current phase</div>
          </div>
          <div className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-4 text-center">
            <div className="text-2xl font-bold text-violet-400">{phase.energy}</div>
            <div className="text-xs text-gray-500">Energy level</div>
          </div>
          <div className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-4 text-center">
            <div className="text-lg font-bold text-amber-400">{user?.fitness_level || "—"}</div>
            <div className="text-xs text-gray-500">Fitness level</div>
          </div>
        </div>
      )}

      {user?.equipment?.length > 0 && (
        <div className="flex flex-wrap gap-2">
          <span className="text-xs text-gray-500">Equipment:</span>
          {user.equipment.map((e) => (
            <span key={e} className="px-2.5 py-1 rounded-full bg-white/5 text-xs text-gray-400">{e}</span>
          ))}
        </div>
      )}

      <button onClick={generate} disabled={loading}
        className="w-full py-4 rounded-xl bg-gradient-to-r from-violet-500 to-blue-500 text-white font-semibold text-lg hover:opacity-90 transition disabled:opacity-40">
        {loading ? "Building your workout..." : "Generate today's workout"}
      </button>

      {loading && <p className="text-sm text-gray-500 animate-pulse text-center">Creating a phase-optimized workout plan...</p>}

      {result && (
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-6">
          <div className="flex items-center gap-2 mb-4">
            <span className="text-lg">{phase?.emoji}</span>
            <span className="text-sm text-gray-400">Day {result.cycle_day} · {result.phase} phase</span>
          </div>
          <div className="text-sm text-gray-200 whitespace-pre-wrap leading-relaxed">{result.workout}</div>
        </div>
      )}
    </div>
  );
}