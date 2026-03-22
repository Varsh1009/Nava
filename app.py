"""
Nava — Your Inner Arc, Every Phase
Period history tracking + cycle-aware wellness.
"""

import streamlit as st
import json
from datetime import date, timedelta
from pathlib import Path
from agents import (
    run_cycle_analysis,
    run_nutrition_plan,
    run_workout_plan,
    run_daily_checkin,
)

# ═══════════════════════════════════════════
# Config
# ═══════════════════════════════════════════
st.set_page_config(page_title="Nava", page_icon="🌙", layout="wide", initial_sidebar_state="expanded")

PROFILE_FILE = Path("user_profile.json")
LOG_FILE = Path("daily_logs.json")

# ═══════════════════════════════════════════
# CSS — dark-mode native, minimal, clean
# ═══════════════════════════════════════════
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
* { font-family: 'Inter', sans-serif; }
.block-container { padding-top: 1.5rem; max-width: 1100px; }
#MainMenu, footer, header { visibility: hidden; }

/* ── Onboarding ── */
.hero { text-align:center; padding:3rem 1rem 2rem; }
.hero h1 { font-size:3rem; font-weight:800; margin:0; background:linear-gradient(135deg,#a78bfa,#60a5fa,#34d399); -webkit-background-clip:text; -webkit-text-fill-color:transparent; }
.hero p { font-size:1.1rem; opacity:0.6; margin-top:0.5rem; }
.form-section { background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.08); border-radius:16px; padding:1.5rem; margin-bottom:1rem; }
.form-section h4 { margin:0 0 1rem; font-weight:600; font-size:0.95rem; opacity:0.7; text-transform:uppercase; letter-spacing:1px; }

/* ── Dashboard ── */
.phase-banner { padding:2rem; border-radius:20px; text-align:center; margin-bottom:1.5rem; position:relative; overflow:hidden; }
.phase-banner::before { content:''; position:absolute; top:0; left:0; right:0; bottom:0; opacity:0.15; border-radius:20px; }
.pb-menstrual { background:linear-gradient(135deg,#991b1b,#dc2626,#b91c1c); }
.pb-follicular { background:linear-gradient(135deg,#065f46,#059669,#047857); }
.pb-ovulatory { background:linear-gradient(135deg,#92400e,#d97706,#b45309); }
.pb-luteal { background:linear-gradient(135deg,#312e81,#6366f1,#4338ca); }
.pb-emoji { font-size:2.5rem; }
.pb-phase { font-size:1.8rem; font-weight:800; color:#fff; margin:0.3rem 0 0.1rem; }
.pb-tagline { font-size:0.95rem; color:rgba(255,255,255,0.75); }
.pb-day { font-size:4rem; font-weight:800; color:#fff; margin:0.5rem 0 0; line-height:1; }
.pb-day-label { font-size:0.85rem; color:rgba(255,255,255,0.6); text-transform:uppercase; letter-spacing:2px; }

/* ── Calendar ── */
.cal-grid { display:grid; grid-template-columns:repeat(7,1fr); gap:6px; margin:0.5rem 0 1.5rem; }
.cal-day { aspect-ratio:1; border-radius:10px; display:flex; flex-direction:column; align-items:center; justify-content:center; font-size:0.8rem; font-weight:500; position:relative; }
.cal-day .day-num { font-weight:600; font-size:0.85rem; }
.cal-day .day-label { font-size:0.6rem; opacity:0.5; margin-top:1px; }
.cal-today { outline:2.5px solid #fff; outline-offset:2px; }
.cal-menstrual { background:rgba(239,68,68,0.25); color:#fca5a5; }
.cal-follicular { background:rgba(52,211,153,0.2); color:#6ee7b7; }
.cal-ovulatory { background:rgba(251,191,36,0.25); color:#fcd34d; }
.cal-luteal { background:rgba(129,140,248,0.2); color:#a5b4fc; }

/* ── Metric cards ── */
.m-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin:1rem 0; }
.m-card { background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.08); border-radius:14px; padding:1.2rem; text-align:center; }
.m-card .m-icon { font-size:1.5rem; }
.m-card .m-val { font-size:1.4rem; font-weight:700; margin:0.3rem 0 0.1rem; }
.m-card .m-label { font-size:0.75rem; opacity:0.5; text-transform:uppercase; letter-spacing:1px; }

/* ── Tip pills ── */
.tip-row { display:flex; flex-wrap:wrap; gap:8px; margin:1rem 0; }
.tip { padding:0.5rem 1rem; border-radius:100px; font-size:0.82rem; font-weight:500; }
.tip-nutrition { background:rgba(52,211,153,0.15); color:#6ee7b7; }
.tip-workout { background:rgba(167,139,250,0.15); color:#c4b5fd; }
.tip-hydration { background:rgba(96,165,250,0.15); color:#93c5fd; }
.tip-rest { background:rgba(251,191,36,0.15); color:#fcd34d; }

/* ── Period history ── */
.history-row { display:flex; align-items:center; gap:12px; padding:0.8rem 1rem; border-radius:12px; background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.06); margin-bottom:8px; }
.history-dot { width:10px; height:10px; border-radius:50%; background:#f87171; flex-shrink:0; }
.history-date { font-weight:600; font-size:0.9rem; }
.history-detail { font-size:0.8rem; opacity:0.5; }
.history-len { margin-left:auto; font-size:0.85rem; font-weight:600; padding:0.2rem 0.7rem; border-radius:100px; background:rgba(255,255,255,0.06); }

/* ── Insights panel ── */
.insight-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:12px; margin:1rem 0; }
.insight-card { background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.08); border-radius:14px; padding:1.2rem; }
.insight-card .i-val { font-size:1.6rem; font-weight:700; }
.insight-card .i-label { font-size:0.75rem; opacity:0.5; margin-top:0.2rem; }

/* ── Timeline ── */
.tl-bar { display:flex; height:10px; border-radius:6px; overflow:hidden; gap:2px; margin:0.5rem 0; }
.tl-seg { height:100%; }
.tl-menstrual { background:#ef4444; }
.tl-follicular { background:#34d399; }
.tl-ovulatory { background:#fbbf24; }
.tl-luteal { background:#818cf8; }
.tl-active { outline:2px solid #fff; outline-offset:1px; border-radius:3px; z-index:1; }
</style>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════
# Data helpers
# ═══════════════════════════════════════════
def load_profile():
    return json.loads(PROFILE_FILE.read_text()) if PROFILE_FILE.exists() else {}

def save_profile(p):
    PROFILE_FILE.write_text(json.dumps(p, indent=2, default=str))

def load_logs():
    return json.loads(LOG_FILE.read_text()) if LOG_FILE.exists() else {}

def save_logs(l):
    LOG_FILE.write_text(json.dumps(l, indent=2, default=str))

def get_today_log():
    logs = load_logs()
    today = str(date.today())
    if today not in logs:
        logs[today] = {"water_ml":0, "workout_done":False, "workout_notes":"",
                       "supplements":{"magnesium":False,"iron":False,"b12":False,"vitamin_d":False},
                       "mood":"", "energy":5, "sleep_hours":0}
        save_logs(logs)
    return logs[today]

def update_today_log(key, value):
    logs = load_logs()
    today = str(date.today())
    if today not in logs:
        logs[today] = get_today_log()
    logs[today][key] = value
    save_logs(logs)


# ═══════════════════════════════════════════
# Period history + cycle math
# ═══════════════════════════════════════════
PHASES = {
    "Menstrual": {"emoji":"🔴","color":"menstrual","vibe":"Rest & restore","energy":"Low",
        "tagline":"Your body is resetting. Be gentle with yourself.",
        "tips":[("Prioritize iron-rich foods","nutrition"),("Gentle yoga or walking","workout"),
                ("Extra water + herbal teas","hydration"),("Rest is productive right now","rest")]},
    "Follicular": {"emoji":"🌱","color":"follicular","vibe":"Rise & build","energy":"Rising",
        "tagline":"Energy climbing. Push your limits.",
        "tips":[("HIIT & heavy compound lifts","workout"),("Lean proteins & fresh foods","nutrition"),
                ("Try learning a new skill","rest"),("Muscle building peaks now","workout")]},
    "Ovulatory": {"emoji":"✨","color":"ovulatory","vibe":"Peak power","energy":"Peak",
        "tagline":"Your strongest window. Chase those PRs.",
        "tips":[("PR attempts & competitions","workout"),("Fiber for estrogen clearance","nutrition"),
                ("Core temp rises — hydrate more","hydration"),("Social energy peaks too","rest")]},
    "Luteal": {"emoji":"🌙","color":"luteal","vibe":"Slow & steady","energy":"Declining",
        "tagline":"Wind down. Metabolism is working overtime.",
        "tips":[("Complex carbs for serotonin","nutrition"),("Moderate intensity only","workout"),
                ("Magnesium for PMS relief","nutrition"),("You burn 100-300 extra cal/day","rest")]},
}


def compute_cycle_stats(period_dates: list[str]) -> dict:
    """Compute stats from a list of period start dates (ISO strings, newest first)."""
    if not period_dates:
        return {"avg_length": 28, "shortest": 28, "longest": 28, "regularity": "N/A", "lengths": []}

    dates = sorted([date.fromisoformat(d) for d in period_dates])
    lengths = [(dates[i+1] - dates[i]).days for i in range(len(dates)-1)]

    if not lengths:
        return {"avg_length": 28, "shortest": 28, "longest": 28, "regularity": "N/A", "lengths": []}

    avg = round(sum(lengths) / len(lengths))
    shortest, longest = min(lengths), max(lengths)
    spread = longest - shortest

    if spread <= 3:
        reg = "Very regular"
    elif spread <= 7:
        reg = "Mostly regular"
    elif spread <= 14:
        reg = "Somewhat irregular"
    else:
        reg = "Irregular"

    return {"avg_length": avg, "shortest": shortest, "longest": longest, "regularity": reg, "lengths": lengths}


def get_current_phase(last_period: date, cycle_length: int = 28) -> dict:
    today = date.today()
    days_since = (today - last_period).days
    cycle_day = (days_since % cycle_length) + 1
    s = cycle_length / 28.0

    if cycle_day <= round(5*s):       phase_name = "Menstrual"
    elif cycle_day <= round(14*s):    phase_name = "Follicular"
    elif cycle_day <= round(17*s):    phase_name = "Ovulatory"
    else:                             phase_name = "Luteal"

    phase_order = list(PHASES.keys())
    idx = phase_order.index(phase_name)
    next_p = phase_order[(idx+1)%4]

    # Days until next phase
    boundaries = {"Menstrual":1, "Follicular":round(5*s)+1, "Ovulatory":round(14*s)+1, "Luteal":round(17*s)+1}
    next_start = boundaries[next_p]
    days_left = next_start - cycle_day
    if days_left <= 0:
        days_left += cycle_length

    # Next period prediction
    days_to_period = cycle_length - cycle_day + 1

    # Calendar for this cycle
    cycle_start_offset = days_since % cycle_length
    cycle_start = today - timedelta(days=cycle_start_offset)
    calendar = []
    for i in range(cycle_length):
        d = cycle_start + timedelta(days=i)
        dn = i + 1
        if dn <= round(5*s):       p = "Menstrual"
        elif dn <= round(14*s):    p = "Follicular"
        elif dn <= round(17*s):    p = "Ovulatory"
        else:                      p = "Luteal"
        calendar.append({"date":d, "day":dn, "phase":p, "today":d==today})

    return {
        "cycle_day": cycle_day, "phase_name": phase_name, "phase": PHASES[phase_name],
        "next_phase": next_p, "days_until_next": days_left,
        "days_to_period": days_to_period, "cycle_length": cycle_length, "calendar": calendar,
    }


# ═══════════════════════════════════════════
# ONBOARDING
# ═══════════════════════════════════════════
profile = load_profile()

if not profile.get("period_history"):
    st.markdown("""<div class="hero"><h1>🌙 Nava</h1><p>Your inner arc, every phase.</p></div>""", unsafe_allow_html=True)

    # Section 1: About you
    st.markdown('<div class="form-section"><h4>👤 About you</h4>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1: name = st.text_input("Name", placeholder="Your name")
    with c2: diet = st.selectbox("Diet", ["Vegetarian", "Vegan", "Non-Vegetarian"])
    with c3: fitness = st.selectbox("Fitness level", ["Beginner", "Intermediate", "Advanced"])

    c1, c2 = st.columns(2)
    with c1: weight = st.number_input("Weight (kg)", 30.0, 200.0, 55.0, 0.5)
    with c2: equipment = st.multiselect("Equipment", ["Bodyweight only","Dumbbells","Barbell + rack","Resistance bands","Yoga mat","Treadmill/bike","Full gym"], default=["Bodyweight only","Yoga mat"])
    st.markdown('</div>', unsafe_allow_html=True)

    # Section 2: Period history
    st.markdown('<div class="form-section"><h4>🩸 Your period history</h4>', unsafe_allow_html=True)
    st.caption("Log your recent period start dates so we can learn your cycle pattern. Add as many as you remember — more data = better predictions.")

    num_periods = st.slider("How many past periods can you remember?", 1, 12, 3, key="num_periods_slider")

    period_dates = []
    cols = st.columns(min(num_periods, 4))
    for i in range(num_periods):
        col = cols[i % len(cols)]
        with col:
            d = st.date_input(
                f"Period {i+1}" + (" (most recent)" if i==0 else ""),
                value=date.today() - timedelta(days=28*i + (14 if i==0 else 0)),
                max_value=date.today(),
                key=f"period_{i}",
            )
            period_dates.append(str(d))

    # Show computed stats preview
    if len(period_dates) >= 2:
        stats = compute_cycle_stats(period_dates)
        st.markdown(f"""<div class="insight-grid">
            <div class="insight-card"><div class="i-val">{stats['avg_length']} days</div><div class="i-label">Avg cycle length</div></div>
            <div class="insight-card"><div class="i-val">{stats['shortest']}-{stats['longest']} days</div><div class="i-label">Range</div></div>
            <div class="insight-card"><div class="i-val">{stats['regularity']}</div><div class="i-label">Regularity</div></div>
        </div>""", unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    if st.button("Start my journey ✨", type="primary", use_container_width=True):
        if not name:
            st.warning("Please enter your name.")
        else:
            stats = compute_cycle_stats(period_dates)
            profile = {
                "name": name, "diet": diet, "fitness": fitness,
                "weight_kg": weight, "equipment": equipment,
                "period_history": sorted(period_dates, reverse=True),
                "avg_cycle_length": stats["avg_length"],
            }
            save_profile(profile)
            st.rerun()
    st.stop()


# ═══════════════════════════════════════════
# MAIN APP
# ═══════════════════════════════════════════
stats = compute_cycle_stats(profile["period_history"])
last_period = date.fromisoformat(profile["period_history"][0])
cycle_len = stats["avg_length"] if stats["avg_length"] > 0 else 28
info = get_current_phase(last_period, cycle_len)

phase = info["phase"]
phase_name = info["phase_name"]
cycle_day = info["cycle_day"]


# ── Sidebar ──
with st.sidebar:
    st.markdown(f"### 🌙 Hey, {profile['name']}")
    st.caption(f"{phase['emoji']} {phase_name} · Day {cycle_day}")
    st.markdown("---")

    st.markdown("#### 🩸 Log new period")
    new_date = st.date_input("Period started on", value=date.today(), max_value=date.today(), key="new_period")
    if st.button("Log this period", key="log_period_btn", use_container_width=True):
        history = profile.get("period_history", [])
        new_str = str(new_date)
        if new_str not in history:
            history.append(new_str)
            history = sorted(history, reverse=True)
            profile["period_history"] = history
            profile["avg_cycle_length"] = compute_cycle_stats(history)["avg_length"]
            save_profile(profile)
            st.rerun()
        else:
            st.info("Already logged.")

    st.markdown("---")
    st.markdown("#### 📊 Your cycle stats")
    st.markdown(f"**Avg length:** {stats['avg_length']} days")
    st.markdown(f"**Range:** {stats['shortest']}–{stats['longest']} days")
    st.markdown(f"**Pattern:** {stats['regularity']}")
    st.markdown(f"**Periods logged:** {len(profile['period_history'])}")

    if stats["lengths"]:
        st.markdown("**Recent cycles:**")
        for i, l in enumerate(reversed(stats["lengths"][-5:])):
            bar_len = min(int(l / 40 * 20), 20)
            color = "🟢" if abs(l - stats["avg_length"]) <= 3 else "🟡" if abs(l - stats["avg_length"]) <= 7 else "🔴"
            st.markdown(f"{color} {l} days")

    st.markdown("---")
    st.markdown(f"🔋 Energy: **{phase['energy']}**")
    st.markdown(f"🥗 Diet: **{profile['diet']}**")
    st.markdown(f"🏋️ Level: **{profile['fitness']}**")
    st.markdown(f"⏭️ Next period in ~**{info['days_to_period']}** days")

    st.markdown("---")
    if st.button("⚙️ Reset profile", key="reset"):
        PROFILE_FILE.unlink(missing_ok=True)
        LOG_FILE.unlink(missing_ok=True)
        st.rerun()


# ── Phase banner ──
st.markdown(f"""<div class="phase-banner pb-{phase['color']}">
    <div class="pb-emoji">{phase['emoji']}</div>
    <div class="pb-phase">{phase_name} Phase</div>
    <div class="pb-tagline">{phase['vibe']} — {phase['tagline']}</div>
    <div class="pb-day">{cycle_day}</div>
    <div class="pb-day-label">Day of your cycle</div>
</div>""", unsafe_allow_html=True)


# ── Timeline bar ──
s = cycle_len / 28.0
segs = {"menstrual":round(5*s), "follicular":round(9*s), "ovulatory":round(3*s)}
segs["luteal"] = cycle_len - segs["menstrual"] - segs["follicular"] - segs["ovulatory"]

tl = '<div class="tl-bar">'
for seg, w in segs.items():
    pct = w / cycle_len * 100
    act = " tl-active" if seg == phase["color"] else ""
    tl += f'<div class="tl-seg tl-{seg}{act}" style="width:{pct}%"></div>'
tl += '</div>'
st.markdown(tl, unsafe_allow_html=True)
st.caption("🔴 Menstrual · 🌱 Follicular · ✨ Ovulatory · 🌙 Luteal")


# ── Calendar ──
st.markdown("#### 📅 This cycle")
weekdays = ["M","T","W","T","F","S","S"]
cal = info["calendar"]

# Pad start to align with weekday
first_weekday = cal[0]["date"].weekday()  # 0=Mon
header = '<div class="cal-grid">'
for wd in weekdays:
    header += f'<div style="text-align:center;font-size:0.7rem;opacity:0.3;font-weight:600;">{wd}</div>'
# Empty padding cells
for _ in range(first_weekday):
    header += '<div></div>'
for d in cal:
    today_cls = " cal-today" if d["today"] else ""
    header += f'<div class="cal-day cal-{d["phase"].lower()}{today_cls}"><span class="day-num">{d["day"]}</span><span class="day-label">{d["date"].strftime("%d %b")}</span></div>'
header += '</div>'
st.markdown(header, unsafe_allow_html=True)


# ── Tips ──
tips_html = '<div class="tip-row">'
for tip_text, tip_cat in phase["tips"]:
    tips_html += f'<span class="tip tip-{tip_cat}">{tip_text}</span>'
tips_html += '</div>'
st.markdown(tips_html, unsafe_allow_html=True)


# ── Metric cards ──
log = get_today_log()
supp_count = sum(1 for v in log["supplements"].values() if v)
st.markdown(f"""<div class="m-grid">
    <div class="m-card"><div class="m-icon">💧</div><div class="m-val">{log['water_ml']}ml</div><div class="m-label">Water</div></div>
    <div class="m-card"><div class="m-icon">{'✅' if log['workout_done'] else '⬜'}</div><div class="m-val">{'Done' if log['workout_done'] else 'Pending'}</div><div class="m-label">Workout</div></div>
    <div class="m-card"><div class="m-icon">😴</div><div class="m-val">{log['sleep_hours']}h</div><div class="m-label">Sleep</div></div>
    <div class="m-card"><div class="m-icon">💊</div><div class="m-val">{supp_count}/4</div><div class="m-label">Supplements</div></div>
</div>""", unsafe_allow_html=True)

st.markdown("")


# ── Period history section ──
st.markdown("#### 🩸 Period history")
history = profile.get("period_history", [])
sorted_dates = sorted([date.fromisoformat(d) for d in history], reverse=True)

for i, d in enumerate(sorted_dates):
    cycle_l = ""
    if i < len(sorted_dates) - 1:
        gap = (d - sorted_dates[i+1]).days
        color_indicator = "🟢" if abs(gap - stats["avg_length"]) <= 3 else "🟡" if abs(gap - stats["avg_length"]) <= 7 else "🔴"
        cycle_l = f'{color_indicator} {gap} days'
    else:
        cycle_l = "—"

    st.markdown(f"""<div class="history-row">
        <div class="history-dot"></div>
        <div><div class="history-date">{d.strftime('%B %d, %Y')}</div>
        <div class="history-detail">{d.strftime('%A')}</div></div>
        <div class="history-len">{cycle_l}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("")


# ═══════════════════════════════════════════
# Tabs
# ═══════════════════════════════════════════
tab_nutrition, tab_workout, tab_tracker, tab_ask = st.tabs(
    ["🍽️ Nutrition", "💪 Workout", "📊 Tracker", "💬 Ask Nava"]
)

with tab_nutrition:
    st.subheader(f"🍽️ {phase_name} phase nutrition")
    protein = round(profile["weight_kg"] * 1.4)
    st.info(f"Daily protein target: **~{protein}g** ({profile['weight_kg']}kg × 1.4g/kg)")

    if st.button("Generate meal plan", type="primary", key="gen_meal"):
        with st.spinner(f"Crafting a {profile['diet']} meal plan..."):
            result = run_nutrition_plan(cycle_day, profile["diet"], profile["weight_kg"])
        st.session_state["meal_plan"] = result
    if "meal_plan" in st.session_state:
        st.markdown(st.session_state["meal_plan"])

with tab_workout:
    st.subheader(f"💪 {phase_name} phase workout")
    st.caption(f"Energy: {phase['energy']} · Level: {profile['fitness']} · Gear: {', '.join(profile['equipment'])}")

    if st.button("Generate workout", type="primary", key="gen_workout"):
        with st.spinner("Building your workout..."):
            result = run_workout_plan(cycle_day, profile["fitness"], ", ".join(profile["equipment"]))
        st.session_state["workout_result"] = result
    if "workout_result" in st.session_state:
        st.markdown(st.session_state["workout_result"])

with tab_tracker:
    st.subheader("📊 Daily tracker")
    log = get_today_log()
    c1, c2 = st.columns(2)

    with c1:
        st.markdown("**💧 Hydration**")
        water = st.number_input("Water (ml)", 0, 5000, log["water_ml"], 250, key="w")
        if water != log["water_ml"]: update_today_log("water_ml", water)
        st.progress(min(water/2500, 1.0), text=f"{water}/2500ml")

        st.markdown("**💊 Supplements**")
        supps = log["supplements"]
        for label, key in [("Magnesium","magnesium"),("Iron","iron"),("B12","b12"),("Vitamin D","vitamin_d")]:
            v = st.checkbox(label, supps.get(key, False), key=f"s_{key}")
            if v != supps.get(key, False):
                supps[key] = v
                update_today_log("supplements", supps)

    with c2:
        st.markdown("**💪 Workout**")
        wd = st.checkbox("Completed workout", log["workout_done"], key="wd")
        if wd != log["workout_done"]: update_today_log("workout_done", wd)
        wn = st.text_area("Notes", log["workout_notes"], height=60, key="wn")
        if wn != log["workout_notes"]: update_today_log("workout_notes", wn)

        st.markdown("**🧠 Wellbeing**")
        en = st.slider("Energy", 1, 10, log["energy"], key="en")
        if en != log["energy"]: update_today_log("energy", en)
        moods = ["","Great","Good","Okay","Low","Irritable","Anxious","Crampy"]
        mi = moods.index(log.get("mood","")) if log.get("mood","") in moods else 0
        mood = st.selectbox("Mood", moods, mi, key="mo")
        if mood != log.get("mood",""): update_today_log("mood", mood)
        sl = st.number_input("Sleep (hours)", 0.0, 14.0, float(log["sleep_hours"]), 0.5, key="sl")
        if sl != log["sleep_hours"]: update_today_log("sleep_hours", sl)

    st.markdown("---")
    if st.button("Get daily feedback", type="primary", key="fb"):
        with st.spinner("Reviewing your day..."):
            fb = run_daily_checkin(cycle_day, get_today_log())
        st.session_state["feedback"] = fb
    if "feedback" in st.session_state:
        st.markdown(st.session_state["feedback"])

with tab_ask:
    st.subheader("💬 Ask Nava")
    st.caption("Cycle, nutrition, workouts, supplements — grounded in science.")
    if "chat" not in st.session_state: st.session_state["chat"] = []
    for m in st.session_state["chat"]:
        with st.chat_message(m["role"]): st.markdown(m["content"])
    if prompt := st.chat_input("e.g. What foods help with cramps?"):
        st.session_state["chat"].append({"role":"user","content":prompt})
        with st.chat_message("user"): st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Searching..."):
                from rag_engine import build_index, query_rag
                idx = build_index()
                q = f"User on day {cycle_day} ({phase_name}), {profile['diet']}, {profile['weight_kg']}kg. Q: {prompt}"
                ans = query_rag(idx, q, 4)
            st.markdown(ans)
            st.session_state["chat"].append({"role":"assistant","content":ans})