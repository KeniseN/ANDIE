// src/api.ts
import { ConditionMode, TurnResponse } from "./types";

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function sendChatTurn(payload: {
  session_id: string;
  condition: ConditionMode;
  user_message: string;
  seconds_since_last_turn: number;
  task_progress_delta: number;
}): Promise<TurnResponse> {
  const res = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    throw new Error(`Chat request failed: ${res.status}`);
  }
  return res.json();
}

export async function resetBackendSession(sessionId: string): Promise<void> {
  await fetch(`${API_BASE}/sessions/${encodeURIComponent(sessionId)}/reset`, {
    method: "POST",
  });
}