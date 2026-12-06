# Reasons 2 Believe — Appraisal-Driven Desktop Companion (ANDIE)

An affective computing research prototype and experimental testbed comparing an **appraisal-driven LLM companion** (`appraisal`) against a **surface-reactive controlled baseline** (`controlled`). Built for CS 6130 (Affective Computing) by Team Resonance.

## Overview

Modern LLM assistants often simulate emotion superficially—mirroring user sentiment turn-by-turn without internal goal persistence, emotional inertia, or causal continuity. **ANDIE** (*Appraisal-Driven Desktop Companion*) pairs a Python psychological appraisal middleware with a React desktop interface to evaluate whether persistent, causally grounded affect improves perceived believability, personality coherence, emotional consistency, and lifelikeness ("more alive").

### Experimental Conditions
1. **`appraisal` (Version B — Experimental):**
   - Evaluates each conversational turn across appraisal dimensions (*goal concurrence*, *urgency*, *unexpectedness*, *agency*) and elapsed time (`seconds_since_last_turn`).
   - Updates continuous mood valence and arousal via a leaky integrator with emotional inertia and exponential time decay.
   - Maintains a dynamic causal backstory that conditions both LLM response generation and the 2D avatar's emotional state and ambient UI palette.
2. **`controlled` (Version A — Baseline):**
   - Maintains identical UI layout, visual parity, and turn-level responsiveness without persistent mood inertia, appraisal state, or causal backstory memory.

---

## Project Structure

```text
reasons-to-believe/
├── backend/
│   ├── main.py                 # FastAPI server (/chat, /reset endpoints + JSONL logging)
│   ├── appraisal_engine.py     # Leaky-integrator mood model, decay math & causal backstory
│   └── llm_client.py           # Groq / LLM inference wrapper
├── frontend/
│   ├── src/
│   │   ├── App.tsx             # Full-viewport chat UI, blind mode, mood gradient & survey link
│   │   ├── App.css             # Responsive edge-to-edge layout & high-contrast input styling
│   │   ├── api.ts              # Backend API client
│   │   ├── types.ts            # Shared TypeScript interfaces for affect & appraisal state
│   │   └── components/
│   │       └── CompanionAvatar.tsx  # 2D animated SVG avatar synced to emotion & valence
│   └── package.json
├── logs/
│   └── turns.jsonl             # Turn-level telemetry (session_id, condition, mood, delta_E)
├── data/
│   ├── survey_responses.csv    # Exported Google Form responses (added during analysis)
│   └── merged_study_results.csv # Auto-generated merged survey + telemetry dataset
├── scripts/
│   └── analyze_study.py        # Paired t-tests, Cohen's dz, correlations & debrief summary
├── requirements.txt            # Python backend and statistical analysis dependencies
├── .env.example                # Environment variable template
└── README.md
```

---

## Quickstart

### 1. Backend Setup (FastAPI)
Create and activate a Python virtual environment, then install dependencies from `requirements.txt`:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your Groq API key:

```bash
cp .env.example .env
```

Edit `.env`:
```env
GROQ_API_KEY=your_groq_api_key_here
```

Start the FastAPI backend server:
```bash
uvicorn backend.main:app --reload --port 8000
```

### 2. Frontend Setup (React + Vite)
In a separate terminal, install Node dependencies and start the Vite dev server:

```bash
cd frontend
npm install
npm run dev
```

Open the local Vite URL (typically `http://localhost:5173`) in your browser.

---

## Key UI & Testing Features

- **Full-Viewport Mood-Tinted Workspace:** In `appraisal` mode, the background gradient dynamically shifts across discrete emotion states (`neutral`, `curious`, `encouraged`, `relieved`, `frustrated`, `anxious`, etc.) and resets to a neutral baseline in `controlled` mode.
- **Blind Study Mode:** Toggle **Blind Study Mode** in the top bar before seating a participant to hide condition selectors (`appraisal` vs. `controlled`) and internal appraisal telemetry.
- **Causal Backstory & State Inspector:** When Blind Mode is off, researchers can inspect real-time *Goal Concurrence*, *Urgency*, *Unexpectedness*, *Turn Delta ($\Delta E$)*, and the companion's current causal backstory.
- **One-Shot Simulation Controls:**
  - **Simulate Return Gap (hrs):** Injects an elapsed time jump (e.g., `12`, `48`, or `100` hours) on the next turn to test exponential mood decay and absence-return appraisal, then automatically resets to `0`.
  - **Task Progress Delta (`-1` to `+1`):** Simulates explicit task setbacks or breakthroughs on the next turn.
- **Pre-Filled Post-Session Survey Button:** Clicking **Open Post-Session Survey** launches the linked Google Form in a new tab with the active `session_id` and blinded condition code (`Version A` = `controlled`, `Version B` = `appraisal`) pre-populated via URL parameters.

---

## Study Protocol & Data Analysis

### Running a Within-Subjects Session
1. Select the participant's assigned **Round 1** condition (`Version A` or `Version B`), enable **Blind Study Mode**, and click **New Session**.
2. Have the participant complete the 3-stage planning task (~6–8 turns: *Goal Setup* $\rightarrow$ *Roadblock & Friction* $\rightarrow$ *Breakthrough & Return Check-In*).
3. Click **Open Post-Session Survey** to record Round 1 ratings (Godspeed Animacy, Guo et al. 2023 Believability subscales, and custom consistency/autonomy items).
4. Click **New Session**, switch to the counterbalanced **Round 2** condition, re-enable **Blind Study Mode**, run the parallel task prompt, and complete Round 2 + the comparative debrief section.

### Merging Logs & Running Statistical Analysis
1. Export the linked Google Form response sheet as CSV and save it to `data/survey_responses.csv`.
2. Run the analysis pipeline from the project root:

```bash
PYTHONPATH=. python scripts/analyze_study.py
```

The script outputs `data/merged_study_results.csv` and prints:
- **Paired Condition Comparisons (`appraisal` vs. `controlled`):** Paired $t$-tests, $p$-values, and Cohen's $d_z$ across overall believability, emotion/personality subscales, Godspeed animacy ("more alive"), perceived consistency, causal explainability, perceived autonomy, and objective turn-to-turn emotional deltas (`mean_emotion_delta`, `large_shift_count`).
- **Autonomy vs. Consistency Trade-Off:** Pearson correlations testing whether perceived autonomy correlates with perceived emotional consistency and objective state stability.
- **Comparative Debrief Summary:** Participant forced-choice preferences for which companion felt "more alive."

---

## References
- Bartneck, C., Kulić, D., Croft, E., & Zoghbi, S. (2009). *Measurement instruments for the anthropomorphism, animacy, likeability, perceived intelligence, and perceived safety of robots.* International Journal of Social Robotics.
- Guo, S., Adamo, N., & Mousas, C. (2023). *Development and validation of a character believability scale for virtual characters.*