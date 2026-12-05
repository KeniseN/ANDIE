from __future__ import annotations

import statistics
from backend.appraisal_engine import AppraisalEngine
from backend.schemas import AgentAffectState

SCENARIO = [
    {
        "label": "Turn 1: Normal task start",
        "msg": "Hey, I'm trying to organize my notes for this paper.",
        "dt": 5.0,
        "progress": 0.1,
    },
    {
        "label": "Turn 2: First roadblock",
        "msg": "Ugh, I'm stuck on how to frame the methodology section and I'm frustrated.",
        "dt": 20.0,
        "progress": -0.3,
    },
    {
        "label": "Turn 3: Continued friction",
        "msg": "Nothing I write makes sense right now, it still feels broken and lost.",
        "dt": 25.0,
        "progress": -0.4,
    },
    {
        "label": "Turn 4: Brief mild positive remark (tests mood inertia)",
        "msg": "Okay, that outline bullet helps a little bit.",
        "dt": 15.0,
        "progress": 0.2,
    },
    {
        "label": "Turn 5: Clear breakthrough",
        "msg": "Awesome, thank you! That worked and the whole argument makes sense now.",
        "dt": 30.0,
        "progress": 0.7,
    },
    {
        "label": "Turn 6: Return after 18 hours away",
        "msg": "Hey, I'm back to polish the conclusion today.",
        "dt": 18 * 3600.0,
        "progress": 0.1,
    },
]


def run_simulation(inertia: float = 0.72) -> None:
    engine = AppraisalEngine(mood_inertia=inertia)
    state = AgentAffectState()
    deltas: list[float] = []

    print(f"=== Reasons 2 Believe: Appraisal Trajectory (mood_inertia={inertia}) ===\n")
    for idx, step in enumerate(SCENARIO, start=1):
        appraisal = engine.compute_appraisal(
            user_message=step["msg"],
            seconds_since_last_turn=step["dt"],
            task_progress_delta=step["progress"],
        )
        state, delta = engine.step(
            prev_state=state,
            appraisal=appraisal,
            seconds_since_last_turn=step["dt"],
        )
        deltas.append(delta)

        print(f"[{step['label']}]")
        print(f"  User:      {step['msg']}")
        print(
            f"  Appraisal: concurrence={appraisal.goal_concurrence:+.2f}, "
            f"urgency={appraisal.urgency:.2f}, unexpected={appraisal.unexpectedness:.2f}"
        )
        print(
            f"  State:     emotion={state.emotion} (int={state.emotion_intensity:.2f}) | "
            f"mood_valence={state.mood_valence:+.3f}, arousal={state.mood_arousal:.3f} | "
            f"delta={delta:.3f}"
        )
        print(f"  Backstory: {state.backstory}\n")

    print("--- Objective Consistency Summary ---")
    print(f"Mean turn-to-turn emotion delta: {statistics.mean(deltas):.3f}")
    print(f"Max single-turn emotion delta:   {max(deltas):.3f}")


if __name__ == "__main__":
    run_simulation(inertia=0.72)