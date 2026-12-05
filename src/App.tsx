// src/App.tsx
import React, { useRef, useState } from "react";
import { resetBackendSession, sendChatTurn } from "./api";
import { CompanionAvatar } from "./components/CompanionAvatar";
import {
  AgentAffectState,
  ChatMessage,
  ConditionMode,
} from "./types";
import "./App.css";

const INITIAL_AFFECT: AgentAffectState = {
  emotion: "neutral",
  emotion_intensity: 0.2,
  mood_valence: 0.0,
  mood_arousal: 0.0,
  backstory: "Starting fresh with no prior emotional shifts.",
};

export default function App() {
  const [sessionId, setSessionId] = useState<string>(() => `sess-${Date.now()}`);
  const [condition, setCondition] = useState<ConditionMode>("appraisal");
  const [blindStudyMode, setBlindStudyMode] = useState<boolean>(false);
  const [showInspector, setShowInspector] = useState<boolean>(true);

  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: "welcome",
      role: "assistant",
      text: "Hey there—what are you working on today, and how can I help?",
      timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      affect: INITIAL_AFFECT,
    },
  ]);
  const [input, setInput] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Optional simulation controls for testing return gaps & task progress
  const [simulatedGapHours, setSimulatedGapHours] = useState<number>(0);
  const [progressDelta, setProgressDelta] = useState<number>(0);

  const [currentAffect, setCurrentAffect] = useState<AgentAffectState>(INITIAL_AFFECT);
  const lastTurnTimeRef = useRef<number>(Date.now());

  async function handleSend(e: React.FormEvent) {
    e.preventDefault();
    const trimmed = input.trim();
    if (!trimmed || loading) return;

    const now = Date.now();
    const elapsedSeconds =
      simulatedGapHours > 0
        ? simulatedGapHours * 3600
        : Math.max(1, (now - lastTurnTimeRef.current) / 1000);
    lastTurnTimeRef.current = now;

    const userMsg: ChatMessage = {
      id: `u-${now}`,
      role: "user",
      text: trimmed,
      timestamp: new Date(now).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
    };

    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);
    setError(null);

    try {
      const res = await sendChatTurn({
        session_id: sessionId,
        condition,
        user_message: trimmed,
        seconds_since_last_turn: elapsedSeconds,
        task_progress_delta: progressDelta,
      });

      const assistantMsg: ChatMessage = {
        id: `a-${Date.now()}`,
        role: "assistant",
        text: res.reply,
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        affect: res.affect_state,
        appraisal: res.appraisal,
        emotionDelta: res.emotion_delta,
      };

      setMessages((prev) => [...prev, assistantMsg]);
      setCurrentAffect(res.affect_state);
      // Reset one-shot simulation overrides after sending
      setSimulatedGapHours(0);
      setProgressDelta(0);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to reach backend");
    } finally {
      setLoading(false);
    }
  }

  async function handleResetSession() {
    await resetBackendSession(sessionId);
    const nextId = `sess-${Date.now()}`;
    setSessionId(nextId);
    setCurrentAffect(INITIAL_AFFECT);
    setSimulatedGapHours(0);
    setProgressDelta(0);
    lastTurnTimeRef.current = Date.now();
    setMessages([
      {
        id: `welcome-${Date.now()}`,
        role: "assistant",
        text: "Session reset. What would you like to work on next?",
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        affect: INITIAL_AFFECT,
      },
    ]);
  }

  const latestAssistant = [...messages]
    .reverse()
    .find((m) => m.role === "assistant" && m.affect);

  return (
    <div className="desktop-shell">
      <header className="top-bar">
        <div>
          <h1>Reasons 2 Believe</h1>
          <span className="subtitle">Appraisal-Driven Desktop Companion</span>
        </div>

        <div className="top-controls">
          <label className="toggle-chip">
            <input
              type="checkbox"
              checked={blindStudyMode}
              onChange={(e) => setBlindStudyMode(e.target.checked)}
            />
            Blind Study Mode
          </label>

          {!blindStudyMode && (
            <>
              <select
                aria-label="Condition Mode"
                value={condition}
                onChange={(e) => setCondition(e.target.value as ConditionMode)}
              >
                <option value="appraisal">Condition: Appraisal-Driven</option>
                <option value="controlled">Condition: Controlled Baseline</option>
              </select>

              <button
                type="button"
                className="ghost-btn"
                onClick={() => setShowInspector((v) => !v)}
              >
                {showInspector ? "Hide State Inspector" : "Show State Inspector"}
              </button>
            </>
          )}

          <button type="button" className="ghost-btn" onClick={handleResetSession}>
            New Session
          </button>
        </div>
      </header>

      <main className="workspace-grid">
        {/* Left column: 2D Companion Avatar + optional Backstory Inspector */}
        <section className="left-pane">
          <CompanionAvatar
            emotion={currentAffect.emotion}
            intensity={currentAffect.emotion_intensity}
            moodValence={currentAffect.mood_valence}
          />

          {!blindStudyMode && showInspector && (
            <div className="inspector-card">
              <h3>Causal Backstory & Appraisal</h3>
              <p className="backstory-text">{currentAffect.backstory}</p>

              {latestAssistant?.appraisal ? (
                <dl className="appraisal-grid">
                  <div>
                    <dt>Goal Concurrence</dt>
                    <dd>{latestAssistant.appraisal.goal_concurrence.toFixed(2)}</dd>
                  </div>
                  <div>
                    <dt>Urgency</dt>
                    <dd>{latestAssistant.appraisal.urgency.toFixed(2)}</dd>
                  </div>
                  <div>
                    <dt>Unexpectedness</dt>
                    <dd>{latestAssistant.appraisal.unexpectedness.toFixed(2)}</dd>
                  </div>
                  <div>
                    <dt>Turn Delta (ΔE)</dt>
                    <dd>{(latestAssistant.emotionDelta ?? 0).toFixed(2)}</dd>
                  </div>
                </dl>
              ) : (
                <p className="muted-note">
                  Baseline mode active (no appraisal state or mood memory).
                </p>
              )}

              <div className="sim-controls">
                <label>
                  Simulate Return Gap (hrs):
                  <input
                    type="number"
                    min={0}
                    max={168}
                    step={1}
                    value={simulatedGapHours}
                    onChange={(e) => setSimulatedGapHours(Number(e.target.value))}
                  />
                </label>
                <label>
                  Task Progress Delta (-1 to +1):
                  <input
                    type="number"
                    min={-1}
                    max={1}
                    step={0.1}
                    value={progressDelta}
                    onChange={(e) => setProgressDelta(Number(e.target.value))}
                  />
                </label>
              </div>
            </div>
          )}
        </section>

        {/* Right column: Desktop Chat Thread */}
        <section className="chat-pane">
          <div className="message-list">
            {messages.map((msg) => (
              <div key={msg.id} className={`bubble-row ${msg.role}`}>
                <div className="bubble">
                  <p>{msg.text}</p>
                  <span className="timestamp">{msg.timestamp}</span>
                </div>
              </div>
            ))}
            {loading && (
              <div className="bubble-row assistant">
                <div className="bubble typing">Thinking…</div>
              </div>
            )}
            {error && <div className="error-banner">{error}</div>}
          </div>

          <form className="composer" onSubmit={handleSend}>
            <input
              type="text"
              placeholder="Type a message..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              disabled={loading}
            />
            <button type="submit" disabled={loading || !input.trim()}>
              Send
            </button>
          </form>
        </section>
      </main>
    </div>
  );
}