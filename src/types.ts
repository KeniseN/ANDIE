// src/types.ts
export type ConditionMode = "controlled" | "appraisal";

export type EmotionLabel =
  | "neutral"
  | "attentive"
  | "encouraging"
  | "concerned"
  | "frustrated_with_task"
  | "warm_welcoming";

export interface AppraisalVector {
  goal_concurrence: number;
  agency: number;
  urgency: number;
  unexpectedness: number;
}

export interface AgentAffectState {
  emotion: EmotionLabel;
  emotion_intensity: number;
  mood_valence: number;
  mood_arousal: number;
  backstory: string;
}

export interface TurnResponse {
  session_id: string;
  turn_index: number;
  condition: ConditionMode;
  reply: string;
  affect_state: AgentAffectState;
  appraisal: AppraisalVector | null;
  emotion_delta: number;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  text: string;
  timestamp: string;
  affect?: AgentAffectState;
  appraisal?: AppraisalVector | null;
  emotionDelta?: number;
}