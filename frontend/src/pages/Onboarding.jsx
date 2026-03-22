import { useState } from "react";
import { createUser, logPeriod } from "../api";

const DIETS = ["Vegetarian", "Vegan", "Non-Vegetarian"];
const FITNESS = ["Beginner", "Intermediate", "Advanced"];
const EQUIPMENT = ["Bodyweight only","Dumbbells","Barbell + rack","Resistance bands","Yoga mat","Treadmill/bike","Full gym"];
const COMMON_VEGGIES = ["Spinach","Broccoli","Sweet potato","Carrots","Bell peppers","Tomatoes","Cauliflower","Zucchini","Kale","Mushrooms","Peas","Beans","Lentils","Chickpeas","Avocado","Cucumber"];
const COMMON_ALLERGIES = ["Peanuts","Tree nuts","Dairy","Gluten","Soy","Eggs","Shellfish","Fish","Sesame"];

export default function Onboarding({ onComplete }) {
  const [step, setStep] = useState(0);
  const [form, setForm] = useState({
    name: "", diet: "Vegetarian", weight_kg: 55, fitness_level: "Beginner",
    equipment: ["Bodyweight only", "Yoga mat"],
    food_likes: [], food_dislikes: [], allergies: [],
  });
  const [periods, setPeriods] = useState([""]);
  const [loading, setLoading] = useState(false);

  const set = (k, v) => setForm((f) => ({ ...f, [k]: v }));
  const toggleList = (key, val) => {
    set(key, form[key].includes(val) ? form[key].filter((x) => x !== val) : [...form[key], val]);
  };

  const handleSubmit = async () => {
    setLoading(true);
    try {
      const res = await createUser(form);
      const uid = res.data.id;
      const validDates = periods.filter((d) => d);
      for (const d of validDates) {
        await logPeriod(uid, d);
      }
      onComplete(String(uid));
    } catch (e) {
      alert("Error: " + (e.response?.data?.detail || e.message));
    }
    setLoading(false);
  };

  const Pill = ({ active, onClick, children }) => (
    <button
      onClick={onClick}
      className={`px-4 py-2 rounded-full text-sm font-medium transition-all ${
        active ? "bg-violet-500 text-white shadow-lg shadow-violet-500/25" : "bg-white/5 text-gray-400 hover:bg-white/10"
      }`}
    >
      {children}
    </button>
  );

  const steps = [
    // Step 0: Name + basics
    <div key="basics" className="space-y-6">
      <h2 className="text-2xl font-bold">About you</h2>
      <div>
        <label className="text-sm text-gray-400 mb-1 block">Your name</label>
        <input value={form.name} onChange={(e) => set("name", e.target.value)} placeholder="Enter your name"
          className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-white placeholder-gray-600 focus:outline-none focus:ring-2 focus:ring-violet-500/50"
        />
      </div>
      <div>
        <label className="text-sm text-gray-400 mb-2 block">Diet</label>
        <div className="flex flex-wrap gap-2">
          {DIETS.map((d) => <Pill key={d} active={form.diet === d} onClick={() => set("diet", d)}>{d}</Pill>)}
        </div>
      </div>
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="text-sm text-gray-400 mb-1 block">Weight (kg)</label>
          <input type="number" value={form.weight_kg} onChange={(e) => set("weight_kg", +e.target.value)}
            className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-violet-500/50"
          />
        </div>
        <div>
          <label className="text-sm text-gray-400 mb-2 block">Fitness level</label>
          <div className="flex flex-wrap gap-2">
            {FITNESS.map((f) => <Pill key={f} active={form.fitness_level === f} onClick={() => set("fitness_level", f)}>{f}</Pill>)}
          </div>
        </div>
      </div>
      <div>
        <label className="text-sm text-gray-400 mb-2 block">Equipment</label>
        <div className="flex flex-wrap gap-2">
          {EQUIPMENT.map((e) => <Pill key={e} active={form.equipment.includes(e)} onClick={() => toggleList("equipment", e)}>{e}</Pill>)}
        </div>
      </div>
    </div>,

    // Step 1: Food preferences
    <div key="food" className="space-y-6">
      <h2 className="text-2xl font-bold">Food preferences</h2>
      <p className="text-gray-400 text-sm">This helps us personalize your meal plans.</p>
      <div>
        <label className="text-sm text-gray-400 mb-2 block">Foods you love (tap to select)</label>
        <div className="flex flex-wrap gap-2">
          {COMMON_VEGGIES.map((v) => <Pill key={v} active={form.food_likes.includes(v)} onClick={() => toggleList("food_likes", v)}>{v}</Pill>)}
        </div>
      </div>
      <div>
        <label className="text-sm text-gray-400 mb-2 block">Foods you dislike</label>
        <div className="flex flex-wrap gap-2">
          {COMMON_VEGGIES.map((v) => <Pill key={v} active={form.food_dislikes.includes(v)} onClick={() => toggleList("food_dislikes", v)}>{v}</Pill>)}
        </div>
      </div>
      <div>
        <label className="text-sm text-gray-400 mb-2 block">Allergies</label>
        <div className="flex flex-wrap gap-2">
          {COMMON_ALLERGIES.map((a) => <Pill key={a} active={form.allergies.includes(a)} onClick={() => toggleList("allergies", a)}>{a}</Pill>)}
        </div>
      </div>
    </div>,

    // Step 2: Period history
    <div key="periods" className="space-y-6">
      <h2 className="text-2xl font-bold">Period history</h2>
      <p className="text-gray-400 text-sm">
        Log your recent period start dates. More data = better predictions and insights.
      </p>
      <div className="space-y-3">
        {periods.map((p, i) => (
          <div key={i} className="flex items-center gap-3">
            <span className="w-3 h-3 rounded-full bg-red-400 shrink-0" />
            <input type="date" value={p} onChange={(e) => { const c = [...periods]; c[i] = e.target.value; setPeriods(c); }}
              className="flex-1 bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-violet-500/50"
            />
            {periods.length > 1 && (
              <button onClick={() => setPeriods(periods.filter((_, j) => j !== i))} className="text-gray-600 hover:text-red-400 text-xl">×</button>
            )}
          </div>
        ))}
      </div>
      <button onClick={() => setPeriods([...periods, ""])}
        className="text-violet-400 text-sm font-medium hover:text-violet-300 transition">
        + Add another period
      </button>

      {periods.filter(Boolean).length >= 2 && (
        <div className="bg-white/5 rounded-xl p-4 border border-white/10">
          <p className="text-sm text-gray-400 mb-2">Preview</p>
          {(() => {
            const ds = periods.filter(Boolean).map((d) => new Date(d)).sort((a, b) => a - b);
            const lens = [];
            for (let i = 0; i < ds.length - 1; i++) lens.push(Math.round((ds[i+1] - ds[i]) / 86400000));
            const avg = Math.round(lens.reduce((a, b) => a + b, 0) / lens.length);
            return (
              <div className="grid grid-cols-3 gap-4 text-center">
                <div><div className="text-2xl font-bold text-violet-400">{avg}</div><div className="text-xs text-gray-500">avg days</div></div>
                <div><div className="text-2xl font-bold text-violet-400">{Math.min(...lens)}–{Math.max(...lens)}</div><div className="text-xs text-gray-500">range</div></div>
                <div><div className="text-2xl font-bold text-violet-400">{lens.length + 1}</div><div className="text-xs text-gray-500">logged</div></div>
              </div>
            );
          })()}
        </div>
      )}
    </div>,
  ];

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100 flex flex-col">
      {/* Hero */}
      <div className="text-center pt-16 pb-8">
        <h1 className="text-5xl font-extrabold bg-gradient-to-r from-violet-400 via-blue-400 to-emerald-400 bg-clip-text text-transparent">
          Nava
        </h1>
        <p className="text-gray-500 mt-2">Your inner arc, every phase.</p>
      </div>

      {/* Progress */}
      <div className="flex gap-2 justify-center mb-8">
        {["Profile", "Food", "Periods"].map((label, i) => (
          <button key={i} onClick={() => setStep(i)}
            className={`px-4 py-1.5 rounded-full text-xs font-medium transition ${
              i === step ? "bg-violet-500 text-white" : i < step ? "bg-violet-500/20 text-violet-300" : "bg-white/5 text-gray-600"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {/* Form */}
      <div className="max-w-lg mx-auto w-full px-4 flex-1">
        {steps[step]}
      </div>

      {/* Navigation */}
      <div className="max-w-lg mx-auto w-full px-4 py-6 flex gap-3">
        {step > 0 && (
          <button onClick={() => setStep(step - 1)}
            className="flex-1 py-3 rounded-xl border border-white/10 text-gray-400 hover:bg-white/5 transition font-medium">
            Back
          </button>
        )}
        {step < 2 ? (
          <button onClick={() => setStep(step + 1)}
            disabled={step === 0 && !form.name}
            className="flex-1 py-3 rounded-xl bg-violet-500 text-white font-semibold hover:bg-violet-400 transition disabled:opacity-30 disabled:cursor-not-allowed">
            Continue
          </button>
        ) : (
          <button onClick={handleSubmit} disabled={loading || !periods.some(Boolean)}
            className="flex-1 py-3 rounded-xl bg-gradient-to-r from-violet-500 to-blue-500 text-white font-semibold hover:opacity-90 transition disabled:opacity-30">
            {loading ? "Setting up..." : "Start my journey ✨"}
          </button>
        )}
      </div>
    </div>
  );
}