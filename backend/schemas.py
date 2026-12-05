from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field

ConditionMode = Literal["controlled", "appraisal"]
EmotionLabel = Literal[
    "neutral",
    "attentive",
    "encouraging",
    "concerned",
    "frustrated_with_task",
    "warm_welcoming",
]

class TurnRequest(BaseModel):
    session_id: str
    condition: ConditionMode
    user_message: str
    seconds_since_last_turn: float = Field(default=5.0, ge=0.0)
    task_progress_delta: float = Field(default=0.0, ge=-1.0, le=1.0)


class AppraisalVector(BaseModel):
    goal_concurrence: float = Field(ge=-1.0, le=1.0)  # obstruction (-1) to alignment (+1)
    agency: float = Field(ge=0.0, le=1.0)            # user/external vs. agent agency
    urgency: float = Field(ge=0.0, le=1.0)           # low to high immediate need
    unexpectedness: float = Field(ge=0.0, le=1.0)    # routine to surprising/return gap


class AgentAffectState(BaseModel):
    emotion: EmotionLabel = "neutral"
    emotion_intensity: float = Field(default=0.2, ge=0.0, le=1.0)
    # Slow mood vector represented across interpretable affect dimensions [-1.0, 1.0]
    mood_valence: float = Field(default=0.0, ge=-1.0, le=1.0)
    mood_arousal: float = Field(default=0.0, ge=-1.0, le=1.0)
    backstory: str = "Starting fresh with no prior emotional shifts."


class TurnTelemetryRecord(BaseModel):
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    session_id: str
    turn_index: int
    condition: ConditionMode
    user_message: str
    appraisal: AppraisalVector | None = None
    prev_emotion: EmotionLabel
    emotion: EmotionLabel
    emotion_intensity: float
    emotion_delta: float
    mood_valence: float
    mood_arousal: float
    backstory: str
    assistant_reply: str