# 🌙 Nava — Your Inner Arc, Every Phase

**An AI-powered fitness and nutrition platform built for women — the first workout coach that adapts to your cycle.**

Most fitness apps treat every day the same. But women's bodies don't work that way. Your hormones shift across four phases every month, changing your strength, endurance, recovery speed, injury risk, metabolism, and nutritional needs. Training against your cycle means slower progress and higher burnout. Training *with* it means faster gains, fewer injuries, and actually enjoying the process.

**Nava** is an intelligent workout and nutrition platform that knows what phase you're in and coaches you accordingly — heavy compound lifts when your estrogen is peaking, restorative yoga when it's not, iron-rich meals during menstruation, complex carbs when progesterone spikes your metabolism.

Built for the **Women of Color Hackathon — Women Empowerment Theme**.

---

## 🎯 Core Features

### 💪 Phase-Optimized Workouts
- AI generates workouts calibrated to your current cycle phase, fitness level, and available equipment
- **Follicular/Ovulatory phases**: HIIT, heavy lifts, PR attempts, explosive training — your body can handle it
- **Luteal phase**: Moderate strength, steady-state cardio, pilates — intensity scales down as progesterone rises
- **Menstrual phase**: Gentle yoga, walking, stretching — active recovery, not forced rest
- Specific exercises, sets, reps, rest times, and intensity guidance

### 🍽️ Cycle-Aware Weekly Meal Plans
- Full 7-day meal plans generated based on your phase, diet (veg/vegan/non-veg), and protein targets
- **Food preference system** — tell Nava what you love, what you hate, and your allergies
- Phase-specific nutrition: iron-rich foods during menstruation, lean proteins during follicular, complex carbs during luteal
- Protein targets calculated from your body weight (1.4g/kg for active women)

### 📊 Daily Wellness Tracker
- Log water intake, workouts, supplements, sleep, energy, and mood
- **Streak tracking** — see how consistent you've been with hydration and workouts
- AI-powered daily check-ins that review your logs and give phase-appropriate feedback
- All data persisted in SQLite — your history is yours

### 📅 Cycle Intelligence (the engine behind it all)
- Log multiple past period dates and Nava calculates your average cycle length, regularity pattern, and predicts your next period
- Auto-detects your current phase from your history — no manual "I'm on day 14" input
- Visual cycle calendar showing phase-colored days with today highlighted
- Irregularity detection: flags cycles that deviate significantly from your average

### 💬 Ask Nava (RAG Chat)
- Ask anything: "What exercises reduce cramps?", "How much protein do I need in my luteal phase?", "Why am I weaker before my period?"
- Answers grounded in a curated knowledge base of cycle physiology, sports nutrition, and exercise science — not hallucinated
- Context-aware: knows your current phase, diet, and weight when answering

---

## 🏗️ Architecture

```
┌─────────────────────────────┐
│   React + Tailwind Frontend │  ← Vite, React Router, Axios
└──────────────┬──────────────┘
               │ REST API
┌──────────────▼──────────────┐
│      FastAPI Backend        │  ← Python, CORS, Pydantic
├──────┬──────────┬───────────┤
│SQLite│  CrewAI  │RAG Engine │
│      │ 4 Agents │LlamaIndex │
│      │          │+ ChromaDB │
└──────┴────┬─────┴───────────┘
            │
   ┌────────▼────────┐
   │ LLaMA 3.1 via   │
   │ Ollama (local)   │
   └──────────────────┘
```

### Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Tailwind CSS v4, Vite, React Router |
| Backend | FastAPI, SQLAlchemy, Pydantic |
| Database | SQLite |
| AI Agents | CrewAI (4 specialist agents) |
| RAG | LlamaIndex, ChromaDB, HuggingFace embeddings (bge-small-en-v1.5) |
| LLM | LLaMA 3.1 (8B) via Ollama — 100% local, no API keys needed |

### AI Agents

| Agent | What it does |
|-------|-------------|
| **Fitness Coach** | Designs phase-optimized workouts with specific exercises, sets, reps, rest periods, and intensity guidance based on cycle phase, fitness level, and equipment |
| **Nutritionist** | Creates meal plans calibrated to cycle phase, dietary preference, food likes/dislikes, allergies, and protein targets |
| **Cycle Specialist** | Analyzes cycle data, determines current phase, explains hormonal context and how it impacts training |
| **Wellness Tracker** | Reviews daily logs (water, sleep, workout, supplements) and gives phase-appropriate feedback and motivation |

All agents query a **RAG knowledge base** — a vector store of curated documents on exercise science, sports nutrition, cycle physiology, and hydration — so every recommendation is evidence-grounded.

---

## 📋 Prerequisites

Before you start, make sure you have:

| Requirement | Check with | Minimum |
|-------------|-----------|---------|
| Python | `python3 --version` | 3.10+ |
| Node.js | `node --version` | 18+ |
| npm | `npm --version` | 9+ |
| Git | `git --version` | any |
| Disk space | — | ~6 GB free (for LLaMA model) |
| RAM | — | 8 GB minimum, 16 GB recommended |

---

## 🚀 Setup Guide

### 1. Clone the repo

```bash
git clone https://github.com/Varsh1009/Nava.git
cd Nava
```

### 2. Install Ollama and pull LLaMA

Ollama runs LLaMA locally — no API keys, no cloud, no cost.

**Install Ollama:**
- **macOS/Windows**: Download from [ollama.com/download](https://ollama.com/download)
- **Linux**: `curl -fsSL https://ollama.com/install.sh | sh`

**Pull the model:**

```bash
# Standard (requires 8GB+ RAM)
ollama pull llama3.1

# Lighter alternative (for 8GB RAM machines)
ollama pull llama3.2:3b
```

> If you use `llama3.2:3b`, update every `llm="ollama/llama3.1"` in `backend/agents.py` to `llm="ollama/llama3.2:3b"`

**Verify it's running:**

```bash
ollama list
```

You should see `llama3.1` listed. If Ollama isn't running, start it with `ollama serve` in a separate terminal.

### 3. Set up the Python backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv

# Activate it
# macOS/Linux:
source venv/bin/activate
# Windows PowerShell:
.\venv\Scripts\Activate

# Install dependencies
pip install --upgrade pip
pip install fastapi uvicorn sqlalchemy
pip install crewai crewai-tools litellm
pip install llama-index llama-index-vector-stores-chroma llama-index-llms-ollama llama-index-embeddings-huggingface
pip install chromadb langchain-community
```

### 4. Test the RAG engine

This ingests the knowledge base into ChromaDB and verifies everything works:

```bash
python rag_engine.py
```

You should see:
```
Ingesting knowledge base documents...
Ingested 12 documents.
```
Followed by a response about workouts. If this works, the backend is ready.

> **First run only**: This downloads the `bge-small-en-v1.5` embedding model (~130MB). Subsequent runs load from cache.

### 5. Start the backend server

```bash
python server.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Verify the API docs at: [http://localhost:8000/docs](http://localhost:8000/docs)

**Keep this terminal running.** Open a new terminal for the next step.

### 6. Set up the React frontend

```bash
cd frontend  # from the project root (Nava/frontend)

# Install dependencies
npm install

# Start the dev server
npm run dev
```

You should see:
```
VITE ready in 370 ms
➜  Local: http://localhost:5173/
```

### 7. Open the app

Go to **[http://localhost:5173](http://localhost:5173)** in your browser.

You'll see the Nava onboarding flow:
1. **Profile** — name, diet, weight, fitness level, equipment
2. **Food preferences** — tap to select likes, dislikes, allergies
3. **Period history** — log past period dates for cycle analysis

After onboarding, you'll land on the dashboard with your current phase, cycle calendar, and daily metrics.

---

## 🖥️ Running the App (after initial setup)

Every time you want to use Nava, you need three things running:

**Terminal 1 — Ollama** (if not running as a service):
```bash
ollama serve
```

**Terminal 2 — Backend:**
```bash
cd Nava/backend
source venv/bin/activate
python server.py
```

**Terminal 3 — Frontend:**
```bash
cd Nava/frontend
npm run dev
```

Then open [http://localhost:5173](http://localhost:5173).

---

## 📁 Project Structure

```
Nava/
├── backend/
│   ├── server.py              # FastAPI REST API
│   ├── models.py              # SQLAlchemy models (User, PeriodLog, DailyLog, MealPlan)
│   ├── agents.py              # CrewAI agent definitions (Fitness Coach, Nutritionist, etc.)
│   ├── rag_engine.py          # LlamaIndex + ChromaDB vector store
│   ├── knowledge_base.py      # Curated documents on cycle science, nutrition, workouts
│   └── nava.db                # SQLite database (auto-created)
├── frontend/
│   ├── src/
│   │   ├── App.jsx            # Router and layout
│   │   ├── api.js             # Axios API client
│   │   ├── pages/
│   │   │   ├── Onboarding.jsx # 3-step setup (profile, food prefs, period history)
│   │   │   ├── Dashboard.jsx  # Phase banner, calendar, metrics, cycle stats
│   │   │   ├── Workout.jsx    # Phase-optimized workout generation
│   │   │   ├── Nutrition.jsx  # Food preferences + weekly meal plans
│   │   │   ├── Tracker.jsx    # Daily logging (water, workout, supplements, mood)
│   │   │   └── Chat.jsx       # RAG-powered Q&A with Nava
│   │   └── components/
│   │       └── Navbar.jsx     # Top bar + bottom tab navigation
│   ├── vite.config.js
│   └── package.json
└── README.md
```

---

## 🔌 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/users` | Create user profile |
| `GET` | `/api/users/:id` | Get profile |
| `PATCH` | `/api/users/:id` | Update profile / food preferences |
| `POST` | `/api/users/:id/periods` | Log a period start date |
| `GET` | `/api/users/:id/periods` | Get period history |
| `DELETE` | `/api/users/:id/periods/:pid` | Delete a period entry |
| `GET` | `/api/users/:id/cycle` | Full dashboard (phase, calendar, stats, streaks, today's log) |
| `PUT` | `/api/users/:id/logs/:date` | Save/update daily tracker |
| `GET` | `/api/users/:id/logs` | Get log history |
| `POST` | `/api/users/:id/ai/workout` | Generate phase-optimized workout |
| `POST` | `/api/users/:id/ai/meal-plan` | Generate 7-day meal plan |
| `POST` | `/api/users/:id/ai/chat` | Ask Nava anything (RAG) |
| `POST` | `/api/users/:id/ai/checkin` | Get daily feedback |

Full interactive docs available at `http://localhost:8000/docs` when the backend is running.

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---------|-----|
| `ollama` command not found | Restart terminal after installing Ollama |
| Model download stuck | Check internet, retry `ollama pull llama3.1` |
| `ModuleNotFoundError` | Make sure venv is activated (`source venv/bin/activate`) |
| `Connection refused` to Ollama | Run `ollama serve` in a separate terminal |
| ChromaDB install fails on Windows | `pip install chromadb --only-binary=:all:` |
| LLaMA responses are slow | Switch to `llama3.2:3b` — faster, still solid |
| Frontend can't reach backend | Make sure backend is running on port 8000, check `vite.config.js` proxy |
| `ECONNREFUSED` on `/api/*` | Backend isn't running — start it with `python server.py` |
| Port 8000 already in use | `lsof -i :8000` to find the process, then `kill -9 <PID>` |
| Port 5173 already in use | `npx vite --port 5174` to use a different port |

---

## 🔮 Future Roadmap

- [ ] Workout history with progressive overload tracking
- [ ] Wearable integration (Apple Health / Google Fit) for auto-logging
- [ ] Community features — share workouts, compare cycle patterns
- [ ] Push notifications for water reminders, supplement tracking
- [ ] Export meal plans as grocery lists
- [ ] Period prediction using ML on historical cycle data
- [ ] Multi-language support

---

## 👩‍💻 Team

Built at the Women of Color Hackathon, 2026.

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.