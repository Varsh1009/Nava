import { useState, useEffect } from "react";
import { getUser, updateUser, genMealPlan, getCycleDashboard } from "../api";

export default function Nutrition({ userId }) {
  const [user, setUser] = useState(null);
  const [cycle, setCycle] = useState(null);
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(false);
  const [editPrefs, setEditPrefs] = useState(false);
  const [weekStart, setWeekStart] = useState(() => {
    const d = new Date();
    d.setDate(d.getDate() - d.getDay() + 1);
    return d.toISOString().split("T")[0];
  });

  useEffect(() => {
    getUser(userId).then((r) => setUser(r.data));
    getCycleDashboard(userId).then((r) => setCycle(r.data.cycle));
  }, [userId]);

  const togglePref = async (field, val) => {
    const list = user[field] || [];
    const next = list.includes(val) ? list.filter((x) => x !== val) : [...list, val];
    await updateUser(userId, { [field]: next });
    setUser((u) => ({ ...u, [field]: next }));
  };

  const generate = async () => {
    setLoading(true);
    const res = await genMealPlan(userId, weekStart);
    setPlan(res.data.days);
    setLoading(false);
  };

  if (!user) return null;

  const protein = Math.round(user.weight_kg * 1.4);
  const VEGGIES = ["Spinach","Broccoli","Sweet potato","Paneer","Tofu","Lentils","Chickpeas","Quinoa","Avocado","Mushrooms","Eggs","Greek yogurt","Oats","Rice","Dal"];

  return (
    <div className="space-y-6 pt-6">
      <h2 className="text-xl font-bold">🍽️ Nutrition</h2>

      {/* Stats bar */}
      <div className="grid grid-cols-3 gap-3">
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-4 text-center">
          <div className="text-2xl font-bold text-emerald-400">~{protein}g</div>
          <div className="text-xs text-gray-500">Daily protein target</div>
        </div>
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-4 text-center">
          <div className="text-2xl font-bold text-violet-400">{user.diet}</div>
          <div className="text-xs text-gray-500">Diet</div>
        </div>
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-4 text-center">
          <div className="text-2xl font-bold text-amber-400">{cycle?.phase?.name || "—"}</div>
          <div className="text-xs text-gray-500">Current phase</div>
        </div>
      </div>

      {/* Food preferences */}
      <div className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-5">
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-sm font-semibold text-gray-400">Food preferences</h3>
          <button onClick={() => setEditPrefs(!editPrefs)} className="text-xs text-violet-400 hover:text-violet-300">
            {editPrefs ? "Done" : "Edit"}
          </button>
        </div>

        {!editPrefs ? (
          <div className="space-y-2">
            {user.food_likes?.length > 0 && (
              <div className="flex flex-wrap gap-1.5">
                <span className="text-xs text-gray-500 mr-1">Likes:</span>
                {user.food_likes.map((f) => <span key={f} className="px-2.5 py-1 rounded-full bg-emerald-500/15 text-emerald-300 text-xs">{f}</span>)}
              </div>
            )}
            {user.food_dislikes?.length > 0 && (
              <div className="flex flex-wrap gap-1.5">
                <span className="text-xs text-gray-500 mr-1">Dislikes:</span>
                {user.food_dislikes.map((f) => <span key={f} className="px-2.5 py-1 rounded-full bg-red-500/15 text-red-300 text-xs">{f}</span>)}
              </div>
            )}
            {user.allergies?.length > 0 && (
              <div className="flex flex-wrap gap-1.5">
                <span className="text-xs text-gray-500 mr-1">Allergies:</span>
                {user.allergies.map((a) => <span key={a} className="px-2.5 py-1 rounded-full bg-amber-500/15 text-amber-300 text-xs">⚠️ {a}</span>)}
              </div>
            )}
            {!user.food_likes?.length && !user.food_dislikes?.length && <p className="text-xs text-gray-600">No preferences set. Tap edit to add.</p>}
          </div>
        ) : (
          <div className="space-y-4">
            <div>
              <label className="text-xs text-gray-500 mb-2 block">Tap to toggle likes (green) / dislikes (red)</label>
              <div className="flex flex-wrap gap-2">
                {VEGGIES.map((v) => {
                  const liked = user.food_likes?.includes(v);
                  const disliked = user.food_dislikes?.includes(v);
                  return (
                    <button key={v} onClick={() => {
                      if (liked) { togglePref("food_likes", v); }
                      else if (disliked) { togglePref("food_dislikes", v); }
                      else { togglePref("food_likes", v); }
                    }}
                    onContextMenu={(e) => { e.preventDefault(); if (disliked) togglePref("food_dislikes", v); else { if (liked) togglePref("food_likes", v); togglePref("food_dislikes", v); }}}
                      className={`px-3 py-1.5 rounded-full text-sm transition ${liked ? "bg-emerald-500/20 text-emerald-300" : disliked ? "bg-red-500/20 text-red-300" : "bg-white/5 text-gray-500"}`}>
                      {v}
                    </button>
                  );
                })}
              </div>
              <p className="text-xs text-gray-600 mt-1">Tap = like, right-click = dislike</p>
            </div>
          </div>
        )}
      </div>

      {/* Generate */}
      <div className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-5">
        <h3 className="text-sm font-semibold text-gray-400 mb-3">📅 Weekly meal plan</h3>
        <div className="flex gap-3 mb-4">
          <div className="flex-1">
            <label className="text-xs text-gray-500 mb-1 block">Week starting</label>
            <input type="date" value={weekStart} onChange={(e) => setWeekStart(e.target.value)}
              className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-2.5 text-white text-sm" />
          </div>
          <button onClick={generate} disabled={loading}
            className="self-end px-6 py-2.5 rounded-xl bg-gradient-to-r from-violet-500 to-blue-500 text-white font-semibold text-sm hover:opacity-90 disabled:opacity-40">
            {loading ? "Generating..." : "Generate"}
          </button>
        </div>

        {loading && <p className="text-sm text-gray-500 animate-pulse text-center py-8">Crafting your personalized meal plan... this takes a few minutes with local LLaMA.</p>}

        {plan && (
          <div className="space-y-4">
            {plan.map((day, i) => (
              <details key={i} className="group">
                <summary className="flex items-center justify-between cursor-pointer py-3 px-4 rounded-xl bg-white/[0.03] hover:bg-white/[0.06] transition">
                  <span className="font-medium">{new Date(day.date).toLocaleDateString("en-US", { weekday: "long", month: "short", day: "numeric" })}</span>
                  <span className="text-xs text-gray-500">Day {day.cycle_day}</span>
                </summary>
                <div className="px-4 py-3 text-sm text-gray-300 whitespace-pre-wrap">{day.plan}</div>
              </details>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}