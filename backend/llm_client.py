# backend/llm_client.py
import os
from groq import Groq
from backend.schemas import AgentAffectState, ConditionMode

BASE_PERSONA = (
    "You are a thoughtful, clear-headed desktop companion helping the user work through "
    "ideas and tasks. Keep responses concise, natural, and helpful."
)

class GroqCompanionClient:
    def __init__(self, model: str | None = None) -> None:
        self.client = Groq(api_key=os.environ["GROQ_API_KEY"])
        self.model = model or os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

    def generate_reply(
        self,
        condition: ConditionMode,
        chat_history: list[dict[str, str]],
        affect_state: AgentAffectState,
    ) -> str:
        if condition == "controlled":
            system_prompt = BASE_PERSONA
        else:
            system_prompt = (
                f"{BASE_PERSONA}\n\n"
                f"[Internal Affect State]\n"
                f"- Current Emotion: {affect_state.emotion} (intensity={affect_state.emotion_intensity})\n"
                f"- Underlying Mood: valence={affect_state.mood_valence}, arousal={affect_state.mood_arousal}\n"
                f"- Causal Backstory: {affect_state.backstory}\n"
                f"Let this affect state and backstory subtly shape your tone and empathy without "
                f"announcing raw variable names unless asked."
            )

        messages = [{"role": "system", "content": system_prompt}, *chat_history]
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.7,
        )
        return completion.choices[0].message.content or ""