from __future__ import annotations

from dataclasses import dataclass, field
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.appraisal_engine import AppraisalEngine
from backend.llm_client import GroqCompanionClient
from backend.schemas import (
    AgentAffectState,
    AppraisalVector,
    TurnRequest,
    TurnTelemetryRecord,
)
from backend.telemetry import TelemetryLogger


@dataclass
class SessionContext:
    turn_index: int = 0
    affect_state: AgentAffectState = field(default_factory=AgentAffectState)
    history: list[dict[str, str]] = field(default_factory=list)


class TurnResponse(BaseModel):
    session_id: str
    turn_index: int
    condition: str
    reply: str
    affect_state: AgentAffectState
    appraisal: AppraisalVector | None = None
    emotion_delta: float


app = FastAPI(title="Reasons 2 Believe API")

# Allow local React dev servers (Vite / CRA)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = AppraisalEngine(mood_inertia=0.72)
llm = GroqCompanionClient()
logger = TelemetryLogger("logs/turns.jsonl")
sessions: dict[str, SessionContext] = {}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/chat", response_model=TurnResponse)
def chat_turn(req: TurnRequest) -> TurnResponse:
    ctx = sessions.setdefault(req.session_id, SessionContext())
    prev_emotion = ctx.affect_state.emotion

    if req.condition == "controlled":
        # Baseline: reacts only to immediate turn cues with no persistent mood memory
        appraisal = None
        next_state = AgentAffectState(
            emotion="neutral",
            emotion_intensity=0.25,
            mood_valence=0.0,
            mood_arousal=0.0,
            backstory="Baseline mode: no persistent appraisal or emotional memory.",
        )
        emotion_delta = 0.0
    else:
        appraisal = engine.compute_appraisal(
            user_message=req.user_message,
            seconds_since_last_turn=req.seconds_since_last_turn,
            task_progress_delta=req.task_progress_delta,
        )
        next_state, emotion_delta = engine.step(
            prev_state=ctx.affect_state,
            appraisal=appraisal,
            seconds_since_last_turn=req.seconds_since_last_turn,
        )

    ctx.history.append({"role": "user", "content": req.user_message})
    try:
        reply = llm.generate_reply(
            condition=req.condition,
            chat_history=ctx.history,
            affect_state=next_state,
        )
    except Exception as exc:
        ctx.history.pop()
        raise HTTPException(status_code=502, detail=f"Groq LLM error: {exc}") from exc
    ctx.history.append({"role": "assistant", "content": reply})
    ctx.history.append({"role": "assistant", "content": reply})

    ctx.turn_index += 1
    ctx.affect_state = next_state

    logger.log_turn(
        TurnTelemetryRecord(
            session_id=req.session_id,
            turn_index=ctx.turn_index,
            condition=req.condition,
            user_message=req.user_message,
            appraisal=appraisal,
            prev_emotion=prev_emotion,
            emotion=next_state.emotion,
            emotion_intensity=next_state.emotion_intensity,
            emotion_delta=emotion_delta,
            mood_valence=next_state.mood_valence,
            mood_arousal=next_state.mood_arousal,
            backstory=next_state.backstory,
            assistant_reply=reply,
        )
    )

    return TurnResponse(
        session_id=req.session_id,
        turn_index=ctx.turn_index,
        condition=req.condition,
        reply=reply,
        affect_state=next_state,
        appraisal=appraisal,
        emotion_delta=emotion_delta,
    )


@app.post("/sessions/{session_id}/reset")
def reset_session(session_id: str) -> dict[str, str]:
    sessions.pop(session_id, None)
    return {"status": "reset", "session_id": session_id}