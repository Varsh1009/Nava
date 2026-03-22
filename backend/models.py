"""Nava — SQLAlchemy models for SQLite."""

from datetime import date, datetime
from sqlalchemy import create_engine, Column, Integer, Float, String, Boolean, Date, DateTime, JSON, ForeignKey
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

DATABASE_URL = "sqlite:///./nava.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    diet = Column(String, default="Vegetarian")           # Vegetarian / Vegan / Non-Vegetarian
    weight_kg = Column(Float, default=55.0)
    fitness_level = Column(String, default="Beginner")     # Beginner / Intermediate / Advanced
    equipment = Column(JSON, default=list)                 # ["Yoga mat", "Dumbbells", ...]
    created_at = Column(DateTime, default=datetime.utcnow)

    # Food preferences
    food_likes = Column(JSON, default=list)                # ["paneer", "broccoli", "quinoa"]
    food_dislikes = Column(JSON, default=list)             # ["tofu", "mushrooms"]
    allergies = Column(JSON, default=list)                 # ["peanuts", "gluten"]

    periods = relationship("PeriodLog", back_populates="user", order_by="PeriodLog.start_date.desc()")
    daily_logs = relationship("DailyLog", back_populates="user", order_by="DailyLog.date.desc()")
    meal_plans = relationship("MealPlan", back_populates="user", order_by="MealPlan.week_start.desc()")


class PeriodLog(Base):
    __tablename__ = "period_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    start_date = Column(Date, nullable=False)
    notes = Column(String, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="periods")


class DailyLog(Base):
    __tablename__ = "daily_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date = Column(Date, nullable=False, default=date.today)

    water_ml = Column(Integer, default=0)
    workout_done = Column(Boolean, default=False)
    workout_notes = Column(String, default="")
    energy = Column(Integer, default=5)                    # 1-10
    mood = Column(String, default="")
    sleep_hours = Column(Float, default=0)
    supplements = Column(JSON, default=dict)               # {"magnesium": true, ...}

    user = relationship("User", back_populates="daily_logs")


class MealPlan(Base):
    __tablename__ = "meal_plans"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    week_start = Column(Date, nullable=False)
    plan_data = Column(JSON, nullable=False)               # Full 7-day plan
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="meal_plans")


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()