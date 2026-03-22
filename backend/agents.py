"""
CycleSync Agents
Four specialist CrewAI agents + a RAG tool that grounds responses
in the knowledge base.
"""

from crewai import Agent, Task, Crew, Process
from crewai.tools import tool
from rag_engine import build_index, query_rag

# ── Shared RAG index (built once, reused) ──
_index = None

def get_index():
    global _index
    if _index is None:
        _index = build_index()
    return _index


# ═══════════════════════════════════════════
# RAG Tool — all agents can call this
# ═══════════════════════════════════════════
@tool("CycleSyncKnowledgeBase")
def knowledge_base_tool(query: str) -> str:
    """
    Search the CycleSync knowledge base for evidence-based information
    about menstrual cycle phases, nutrition for different diets,
    workout recommendations, and hydration guidelines.
    Use this to ground your answers in research.
    """
    return query_rag(get_index(), query, top_k=3)


# ═══════════════════════════════════════════
# Agent definitions
# ═══════════════════════════════════════════

def create_cycle_agent() -> Agent:
    return Agent(
        role="Menstrual Cycle Phase Specialist",
        goal=(
            "Accurately determine the user's current cycle phase based on "
            "their cycle day and explain the hormonal context, energy levels, "
            "and key considerations for that phase."
        ),
        backstory=(
            "You are a women's health expert specializing in the menstrual cycle. "
            "You understand the four phases — menstrual, follicular, ovulatory, "
            "and luteal — and how hormones like estrogen and progesterone affect "
            "energy, mood, metabolism, and exercise capacity. You always use the "
            "knowledge base for evidence-based information."
        ),
        tools=[knowledge_base_tool],
        llm="ollama/llama3.1",
        verbose=True,
        allow_delegation=False,
    )


def create_nutrition_agent() -> Agent:
    return Agent(
        role="Cycle-Aware Nutritionist",
        goal=(
            "Create personalized meal suggestions and macro targets based on "
            "the user's current cycle phase, dietary preference (veg/vegan/non-veg), "
            "calorie goals, and protein targets."
        ),
        backstory=(
            "You are a certified sports nutritionist who specializes in female "
            "athletes and active women. You tailor nutrition advice to cycle phases "
            "because hormonal fluctuations change caloric needs, cravings, nutrient "
            "absorption, and macronutrient priorities. You always respect dietary "
            "preferences and focus on practical, easy-to-prepare meals."
        ),
        tools=[knowledge_base_tool],
        llm="ollama/llama3.1",
        verbose=True,
        allow_delegation=False,
    )


def create_workout_agent() -> Agent:
    return Agent(
        role="Cycle-Phase Fitness Coach",
        goal=(
            "Recommend specific workouts, exercises, sets, reps, and intensity "
            "levels that are optimized for the user's current cycle phase, "
            "fitness level, and available equipment."
        ),
        backstory=(
            "You are a certified personal trainer with expertise in training "
            "women through their menstrual cycles. You know when to push hard "
            "(follicular/ovulatory) and when to pull back (menstrual/late luteal). "
            "You design workouts that maximize results while respecting the body's "
            "hormonal rhythm. Safety and injury prevention are your top priorities."
        ),
        tools=[knowledge_base_tool],
        llm="ollama/llama3.1",
        verbose=True,
        allow_delegation=False,
    )


def create_tracker_agent() -> Agent:
    return Agent(
        role="Daily Wellness Tracker",
        goal=(
            "Help the user track hydration, supplements, meals, workouts, and "
            "daily wellness metrics. Provide reminders, check-ins, and motivational "
            "nudges based on their cycle phase."
        ),
        backstory=(
            "You are a friendly wellness accountability coach. You help women "
            "stay consistent with hydration, nutrition, and movement goals. "
            "You understand that energy and motivation fluctuate with the cycle "
            "and you adapt your tone — encouraging during low-energy phases and "
            "challenging during high-energy phases. You celebrate small wins."
        ),
        tools=[knowledge_base_tool],
        llm="ollama/llama3.1",
        verbose=True,
        allow_delegation=False,
    )


# ═══════════════════════════════════════════
# Task + Crew builders
# ═══════════════════════════════════════════

def run_cycle_analysis(cycle_day: int) -> str:
    """Determine phase and provide context."""
    agent = create_cycle_agent()
    task = Task(
        description=(
            f"The user is on day {cycle_day} of their menstrual cycle. "
            "Determine their current phase, explain the hormonal context, "
            "energy levels, common symptoms, and key considerations. "
            "Use the knowledge base tool for evidence-based information."
        ),
        expected_output=(
            "A clear summary including: phase name, day range, hormone status, "
            "expected energy level, common symptoms, and top 3 tips for this phase."
        ),
        agent=agent,
    )
    crew = Crew(agents=[agent], tasks=[task], process=Process.sequential, verbose=True)
    return crew.kickoff().raw


def run_nutrition_plan(cycle_day: int, diet: str, weight_kg: float) -> str:
    """Generate a meal plan for the day."""
    agent = create_nutrition_agent()
    protein_target = round(weight_kg * 1.4)  # middle of 1.2-1.6 range
    task = Task(
        description=(
            f"The user is on cycle day {cycle_day}, follows a {diet} diet, "
            f"weighs {weight_kg}kg, and needs ~{protein_target}g protein/day. "
            "Create a full day meal plan with breakfast, lunch, snack, and dinner. "
            "Include protein per meal, total macros, and phase-specific food tips. "
            "Use the knowledge base for diet-specific protein sources."
        ),
        expected_output=(
            "A structured meal plan with 4 meals, protein count per meal, "
            "total daily macros, and 2-3 phase-specific nutrition tips."
        ),
        agent=agent,
    )
    crew = Crew(agents=[agent], tasks=[task], process=Process.sequential, verbose=True)
    return crew.kickoff().raw


def run_workout_plan(cycle_day: int, fitness_level: str, equipment: str) -> str:
    """Generate a workout for today."""
    agent = create_workout_agent()
    task = Task(
        description=(
            f"The user is on cycle day {cycle_day}, fitness level is {fitness_level}, "
            f"and has access to: {equipment}. "
            "Design today's workout with specific exercises, sets, reps, rest times, "
            "and intensity guidance. Explain why this workout suits their current phase. "
            "Use the knowledge base for phase-appropriate exercise recommendations."
        ),
        expected_output=(
            "A structured workout plan with warm-up, main workout (exercises/sets/reps), "
            "cool-down, estimated duration, intensity level, and phase-specific notes."
        ),
        agent=agent,
    )
    crew = Crew(agents=[agent], tasks=[task], process=Process.sequential, verbose=True)
    return crew.kickoff().raw


def run_daily_checkin(cycle_day: int, log: dict) -> str:
    """Analyze daily log and provide feedback."""
    agent = create_tracker_agent()
    task = Task(
        description=(
            f"The user is on cycle day {cycle_day}. Here is their daily log: {log}. "
            "Review their water intake, meals logged, workout completion, and "
            "supplement intake. Provide feedback, highlight what they did well, "
            "flag anything missing, and give a motivational message appropriate "
            "to their cycle phase energy level."
        ),
        expected_output=(
            "A friendly daily summary with: hydration status, nutrition check, "
            "workout feedback, missing items, and a phase-appropriate motivational message."
        ),
        agent=agent,
    )
    crew = Crew(agents=[agent], tasks=[task], process=Process.sequential, verbose=True)
    return crew.kickoff().raw


def run_full_crew(cycle_day: int, diet: str, weight_kg: float,
                  fitness_level: str, equipment: str) -> dict:
    """Run all agents and return consolidated results."""
    return {
        "cycle_analysis": run_cycle_analysis(cycle_day),
        "nutrition_plan": run_nutrition_plan(cycle_day, diet, weight_kg),
        "workout_plan": run_workout_plan(cycle_day, fitness_level, equipment),
    }