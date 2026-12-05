from __future__ import annotations

from backend.schemas import AgentAffectState, AppraisalVector, EmotionLabel

FRUSTRATION_CUES = (
    "stuck", "confused", "frustrated", "annoyed", "not working",
    "broken", "ugh", "lost", "wrong", "cant figure out", "can't figure out"
)
PRAISE_CUES = (
    "thanks", "thank you", "awesome", "great", "helpful",
    "that worked", "makes sense", "perfect"
)

class AppraisalEngine:
    def __init__(self, mood_inertia: float = 0.72) -> None:
        # Higher inertia (closer to 1.0) resists wild turn-to-turn mood swings
        self.mood_inertia = mood_inertia

    def compute_appraisal(
        self,
        user_message: str,
        seconds_since_last_turn: float,
        task_progress_delta: float,
    ) -> AppraisalVector:
        text = user_message.lower()
        frustration_hits = sum(1 for cue in FRUSTRATION_CUES if cue in text)
        praise_hits = sum(1 for cue in PRAISE_CUES if cue in text)

        # Goal concurrence: positive when making progress/praise, negative when stuck/obstructed
        raw_concurrence = (
            task_progress_delta
            + 0.35 * min(praise_hits, 2)
            - 0.45 * min(frustration_hits, 2)
        )
        goal_concurrence = max(-1.0, min(1.0, raw_concurrence))

        # Urgency: elevated when user expresses trouble or high immediacy
        urgency = min(1.0, 0.25 + 0.35 * frustration_hits + (0.2 if "?" in text else 0.0))

        # Unexpectedness: elevated when returning after a long absence (e.g., > 12 hours)
        long_absence = seconds_since_last_turn >= 43200.0
        unexpectedness = min(1.0, (0.65 if long_absence else 0.15) + 0.15 * frustration_hits)

        # Agency: higher when user is actively driving/asking for collaborative guidance
        agency = min(1.0, 0.5 + 0.2 * (1 if "?" in text or praise_hits > 0 else 0))

        return AppraisalVector(
            goal_concurrence=round(goal_concurrence, 3),
            agency=round(agency, 3),
            urgency=round(urgency, 3),
            unexpectedness=round(unexpectedness, 3),
        )

    def step(
        self,
        prev_state: AgentAffectState,
        appraisal: AppraisalVector,
        seconds_since_last_turn: float,
    ) -> tuple[AgentAffectState, float]:
        # Decay mood slightly during long absences before blending current appraisal
        absence_decay = 0.85 if seconds_since_last_turn >= 43200.0 else 1.0
        decayed_valence = prev_state.mood_valence * absence_decay
        decayed_arousal = prev_state.mood_arousal * absence_decay

        target_valence = appraisal.goal_concurrence
        target_arousal = min(1.0, 0.5 * appraisal.urgency + 0.5 * appraisal.unexpectedness)

        alpha = self.mood_inertia
        new_valence = round(alpha * decayed_valence + (1.0 - alpha) * target_valence, 3)
        new_arousal = round(alpha * decayed_arousal + (1.0 - alpha) * target_arousal, 3)

        emotion, intensity, backstory = self._select_emotion_and_backstory(
            appraisal=appraisal,
            mood_valence=new_valence,
            seconds_since_last_turn=seconds_since_last_turn,
        )

        # Objective turn-to-turn emotional shift magnitude
        emotion_delta = round(abs(intensity - prev_state.emotion_intensity) + (
            0.35 if emotion != prev_state.emotion else 0.0
        ), 3)

        next_state = AgentAffectState(
            emotion=emotion,
            emotion_intensity=round(intensity, 3),
            mood_valence=new_valence,
            mood_arousal=new_arousal,
            backstory=backstory,
        )
        return next_state, emotion_delta

    def _select_emotion_and_backstory(
        self,
        appraisal: AppraisalVector,
        mood_valence: float,
        seconds_since_last_turn: float,
    ) -> tuple[EmotionLabel, float, str]:
        if seconds_since_last_turn >= 43200.0 and appraisal.goal_concurrence >= -0.2:
            hours = round(seconds_since_last_turn / 3600.0, 1)
            return (
                "warm_welcoming",
                0.65,
                f"User returned after {hours} hours away; greeting warmly while keeping steadiness.",
            )

        if appraisal.goal_concurrence <= -0.35 and appraisal.urgency >= 0.5:
            return (
                "concerned",
                min(0.95, 0.55 + abs(appraisal.goal_concurrence) * 0.4),
                "User hit a roadblock or frustration point, so I feel concerned and focused on helping unblock them.",
            )

        if appraisal.goal_concurrence >= 0.35:
            return (
                "encouraging",
                min(0.9, 0.5 + appraisal.goal_concurrence * 0.4),
                "User is making solid progress or sharing positive momentum, reinforcing an encouraging stance.",
            )

        if mood_valence < -0.25:
            return (
                "attentive",
                0.55,
                "Recent turns carried some friction, so I am staying attentive and supportive rather than swinging upbeat.",
            )

        return (
            "neutral",
            0.3,
            "Routine conversational turn with balanced goal alignment.",
        )