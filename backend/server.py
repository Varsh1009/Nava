"""Nava — FastAPI backend."""

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import date, timedelta
from typing import Optional
import math

from models import init_db, get_db, User, PeriodLog, DailyLog, MealPlan
from agents import run_nutrition_plan, run_workout_plan, run_daily_checkin
from rag_engine import build_index, query_rag

app = FastAPI(title="Nava API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

init_db()

# ── Lazy RAG index ──
_rag_index = None
def get_rag_index():
    global _rag_index
    if _rag_index is None:
        _rag_index = build_index()
    return _rag_index


# ═══════════════════════════════════════════
# Schemas
# ═══════════════════════════════════════════
class UserCreate(BaseModel):
    name: str
    diet: str = "Vegetarian"
    weight_kg: float = 55.0
    fitness_level: str = "Beginner"
    equipment: list[str] = ["Bodyweight only", "Yoga mat"]
    food_likes: list[str] = []
    food_dislikes: list[str] = []
    allergies: list[str] = []

class UserUpdate(BaseModel):
    name: Optional[str] = None
    diet: Optional[str] = None
    weight_kg: Optional[float] = None
    fitness_level: Optional[str] = None
    equipment: Optional[list[str]] = None
    food_likes: Optional[list[str]] = None
    food_dislikes: Optional[list[str]] = None
    allergies: Optional[list[str]] = None

class PeriodCreate(BaseModel):
    start_date: date
    notes: str = ""

class DailyLogUpdate(BaseModel):
    water_ml: Optional[int] = None
    workout_done: Optional[bool] = None
    workout_notes: Optional[str] = None
    energy: Optional[int] = None
    mood: Optional[str] = None
    sleep_hours: Optional[float] = None
    supplements: Optional[dict] = None

class ChatMessage(BaseModel):
    message: str

class MealPlanRequest(BaseModel):
    week_start: date


# ═══════════════════════════════════════════
# Cycle calculation
# ═══════════════════════════════════════════
PHASE_INFO = {
    "Menstrual":  {"emoji": "🔴", "energy": "Low",      "vibe": "Rest & restore",  "color": "#ef4444"},
    "Follicular": {"emoji": "🌱", "energy": "Rising",   "vibe": "Rise & build",    "color": "#34d399"},
    "Ovulatory":  {"emoji": "✨", "energy": "Peak",     "vibe": "Peak power",      "color": "#fbbf24"},
    "Luteal":     {"emoji": "🌙", "energy": "Declining", "vibe": "Slow & steady",   "color": "#818cf8"},
}

def compute_cycle(periods: list[PeriodLog]) -> dict:
    if not periods:
        return {"cycle_day": None, "phase": None, "stats": None, "calendar": [], "prediction": None}

    dates = sorted([p.start_date for p in periods])
    lengths = [(dates[i+1] - dates[i]).days for i in range(len(dates)-1)]

    avg_len = round(sum(lengths) / len(lengths)) if lengths else 28
    avg_len = max(21, min(40, avg_len))
    shortest = min(lengths) if lengths else avg_len
    longest = max(lengths) if lengths else avg_len
    spread = longest - shortest
    regularity = "Very regular" if spread <= 3 else "Mostly regular" if spread <= 7 else "Somewhat irregular" if spread <= 14 else "Irregular"

    last = dates[-1]
    today = date.today()
    days_since = (today - last).days
    cycle_day = (days_since % avg_len) + 1
    s = avg_len / 28.0

    if cycle_day <= round(5*s):     phase_name = "Menstrual"
    elif cycle_day <= round(14*s):  phase_name = "Follicular"
    elif cycle_day <= round(17*s):  phase_name = "Ovulatory"
    else:                           phase_name = "Luteal"

    # Calendar
    cycle_start_offset = days_since % avg_len
    cycle_start = today - timedelta(days=cycle_start_offset)
    calendar = []
    for i in range(avg_len):
        d = cycle_start + timedelta(days=i)
        dn = i + 1
        if dn <= round(5*s):     p = "Menstrual"
        elif dn <= round(14*s):  p = "Follicular"
        elif dn <= round(17*s):  p = "Ovulatory"
        else:                    p = "Luteal"
        calendar.append({"date": str(d), "day": dn, "phase": p, "is_today": d == today})

    # Next period prediction
    next_period = last + timedelta(days=avg_len)
    while next_period <= today:
        next_period += timedelta(days=avg_len)

    return {
        "cycle_day": cycle_day,
        "phase": {**PHASE_INFO[phase_name], "name": phase_name},
        "stats": {
            "avg_length": avg_len, "shortest": shortest, "longest": longest,
            "regularity": regularity, "total_logged": len(periods),
            "lengths": lengths[-12:],
        },
        "calendar": calendar,
        "prediction": {"next_period": str(next_period), "days_until": (next_period - today).days},
    }


def compute_streak(logs: list[DailyLog]) -> dict:
    if not logs:
        return {"water_streak": 0, "workout_streak": 0, "current_water": 0, "current_workout": 0}

    today = date.today()
    water_streak = 0
    workout_streak = 0
    log_map = {l.date: l for l in logs}

    for i in range(60):
        d = today - timedelta(days=i)
        l = log_map.get(d)
        if l and l.water_ml >= 2000:
            if i == water_streak: water_streak += 1
        if l and l.workout_done:
            if i == workout_streak: workout_streak += 1

    return {"water_streak": water_streak, "workout_streak": workout_streak}


# ═══════════════════════════════════════════
# Routes: User
# ═══════════════════════════════════════════
@app.post("/api/users")
def create_user(data: UserCreate, db: Session = Depends(get_db)):
    user = User(**data.model_dump())
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "name": user.name}

@app.get("/api/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: raise HTTPException(404, "User not found")
    return {
        "id": user.id, "name": user.name, "diet": user.diet,
        "weight_kg": user.weight_kg, "fitness_level": user.fitness_level,
        "equipment": user.equipment or [],
        "food_likes": user.food_likes or [], "food_dislikes": user.food_dislikes or [],
        "allergies": user.allergies or [],
    }

@app.patch("/api/users/{user_id}")
def update_user(user_id: int, data: UserUpdate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: raise HTTPException(404, "User not found")
    for k, v in data.model_dump(exclude_none=True).items():
        setattr(user, k, v)
    db.commit()
    return {"status": "updated"}


# ═══════════════════════════════════════════
# Routes: Periods
# ═══════════════════════════════════════════
@app.post("/api/users/{user_id}/periods")
def log_period(user_id: int, data: PeriodCreate, db: Session = Depends(get_db)):
    existing = db.query(PeriodLog).filter(PeriodLog.user_id == user_id, PeriodLog.start_date == data.start_date).first()
    if existing: raise HTTPException(400, "Period already logged for this date")
    period = PeriodLog(user_id=user_id, start_date=data.start_date, notes=data.notes)
    db.add(period)
    db.commit()
    return {"id": period.id, "start_date": str(period.start_date)}

@app.get("/api/users/{user_id}/periods")
def get_periods(user_id: int, db: Session = Depends(get_db)):
    periods = db.query(PeriodLog).filter(PeriodLog.user_id == user_id).order_by(PeriodLog.start_date.desc()).all()
    return [{"id": p.id, "start_date": str(p.start_date), "notes": p.notes} for p in periods]

@app.delete("/api/users/{user_id}/periods/{period_id}")
def delete_period(user_id: int, period_id: int, db: Session = Depends(get_db)):
    p = db.query(PeriodLog).filter(PeriodLog.id == period_id, PeriodLog.user_id == user_id).first()
    if not p: raise HTTPException(404)
    db.delete(p)
    db.commit()
    return {"status": "deleted"}


# ═══════════════════════════════════════════
# Routes: Cycle dashboard
# ═══════════════════════════════════════════
@app.get("/api/users/{user_id}/cycle")
def get_cycle_info(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: raise HTTPException(404)
    periods = db.query(PeriodLog).filter(PeriodLog.user_id == user_id).order_by(PeriodLog.start_date).all()
    cycle = compute_cycle(periods)
    logs = db.query(DailyLog).filter(DailyLog.user_id == user_id).all()
    streaks = compute_streak(logs)
    today_log = db.query(DailyLog).filter(DailyLog.user_id == user_id, DailyLog.date == date.today()).first()

    return {
        "user": {"name": user.name, "diet": user.diet, "fitness_level": user.fitness_level},
        "cycle": cycle,
        "streaks": streaks,
        "today": {
            "water_ml": today_log.water_ml if today_log else 0,
            "workout_done": today_log.workout_done if today_log else False,
            "sleep_hours": today_log.sleep_hours if today_log else 0,
            "supplements": today_log.supplements if today_log else {},
            "energy": today_log.energy if today_log else 5,
            "mood": today_log.mood if today_log else "",
        },
    }


# ═══════════════════════════════════════════
# Routes: Daily log
# ═══════════════════════════════════════════
@app.put("/api/users/{user_id}/logs/{log_date}")
def upsert_daily_log(user_id: int, log_date: date, data: DailyLogUpdate, db: Session = Depends(get_db)):
    log = db.query(DailyLog).filter(DailyLog.user_id == user_id, DailyLog.date == log_date).first()
    if not log:
        log = DailyLog(user_id=user_id, date=log_date)
        db.add(log)
    for k, v in data.model_dump(exclude_none=True).items():
        setattr(log, k, v)
    db.commit()
    return {"status": "saved"}

@app.get("/api/users/{user_id}/logs")
def get_logs(user_id: int, days: int = 30, db: Session = Depends(get_db)):
    since = date.today() - timedelta(days=days)
    logs = db.query(DailyLog).filter(DailyLog.user_id == user_id, DailyLog.date >= since).order_by(DailyLog.date.desc()).all()
    return [{
        "date": str(l.date), "water_ml": l.water_ml, "workout_done": l.workout_done,
        "energy": l.energy, "mood": l.mood, "sleep_hours": l.sleep_hours,
        "supplements": l.supplements or {},
    } for l in logs]


# ═══════════════════════════════════════════
# Routes: AI features
# ═══════════════════════════════════════════
@app.post("/api/users/{user_id}/ai/meal-plan")
def generate_meal_plan(user_id: int, req: MealPlanRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: raise HTTPException(404)
    periods = db.query(PeriodLog).filter(PeriodLog.user_id == user_id).order_by(PeriodLog.start_date).all()
    cycle = compute_cycle(periods)
    cycle_day = cycle.get("cycle_day", 1) or 1

    food_context = ""
    if user.food_likes: food_context += f" Likes: {', '.join(user.food_likes)}."
    if user.food_dislikes: food_context += f" Dislikes: {', '.join(user.food_dislikes)}."
    if user.allergies: food_context += f" Allergies: {', '.join(user.allergies)}."

    days = []
    for i in range(7):
        d = req.week_start + timedelta(days=i)
        day_cycle = ((cycle_day - 1 + i) % (cycle.get("stats", {}).get("avg_length", 28))) + 1
        result = run_nutrition_plan(day_cycle, user.diet + food_context, user.weight_kg)
        days.append({"date": str(d), "cycle_day": day_cycle, "plan": result})

    plan = MealPlan(user_id=user_id, week_start=req.week_start, plan_data=days)
    db.add(plan)
    db.commit()
    return {"id": plan.id, "days": days}

@app.post("/api/users/{user_id}/ai/workout")
def generate_workout(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: raise HTTPException(404)
    periods = db.query(PeriodLog).filter(PeriodLog.user_id == user_id).order_by(PeriodLog.start_date).all()
    cycle = compute_cycle(periods)
    cycle_day = cycle.get("cycle_day", 1) or 1
    result = run_workout_plan(cycle_day, user.fitness_level, ", ".join(user.equipment or []))
    return {"workout": result, "cycle_day": cycle_day, "phase": cycle.get("phase", {}).get("name", "")}

@app.post("/api/users/{user_id}/ai/chat")
def chat(user_id: int, msg: ChatMessage, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: raise HTTPException(404)
    periods = db.query(PeriodLog).filter(PeriodLog.user_id == user_id).order_by(PeriodLog.start_date).all()
    cycle = compute_cycle(periods)
    cycle_day = cycle.get("cycle_day", 1) or 1
    phase = cycle.get("phase", {}).get("name", "unknown")

    idx = get_rag_index()
    q = f"User on day {cycle_day} ({phase} phase), {user.diet} diet, {user.weight_kg}kg. Q: {msg.message}"
    answer = query_rag(idx, q, top_k=4)
    return {"answer": answer, "cycle_day": cycle_day, "phase": phase}

@app.post("/api/users/{user_id}/ai/checkin")
def daily_checkin(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: raise HTTPException(404)
    periods = db.query(PeriodLog).filter(PeriodLog.user_id == user_id).order_by(PeriodLog.start_date).all()
    cycle = compute_cycle(periods)
    cycle_day = cycle.get("cycle_day", 1) or 1
    today_log = db.query(DailyLog).filter(DailyLog.user_id == user_id, DailyLog.date == date.today()).first()
    log_dict = {
        "water_ml": today_log.water_ml if today_log else 0,
        "workout_done": today_log.workout_done if today_log else False,
        "supplements": today_log.supplements if today_log else {},
        "energy": today_log.energy if today_log else 5,
        "mood": today_log.mood if today_log else "",
        "sleep_hours": today_log.sleep_hours if today_log else 0,
    }
    result = run_daily_checkin(cycle_day, log_dict)
    return {"feedback": result}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)