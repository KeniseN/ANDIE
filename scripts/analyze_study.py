from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

def load_turn_telemetry(jsonl_path: str = "logs/turns.jsonl") -> pd.DataFrame:
    path = Path(jsonl_path)
    if not path.exists():
        raise FileNotFoundError(f"Telemetry file not found: {jsonl_path}")

    rows = [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    df = pd.DataFrame(rows)

    # Aggregate turn-level logs to one summary row per session_id
    agg = (
        df.groupby(["session_id", "condition"], as_index=False)
        .agg(
            total_turns=("turn_index", "max"),
            mean_emotion_delta=("emotion_delta", "mean"),
            max_emotion_delta=("emotion_delta", "max"),
            std_mood_valence=("mood_valence", "std"),
            # Count large abrupt spikes (e.g., delta >= 0.45) as potential unexplained jumps
            large_shift_count=("emotion_delta", lambda s: int((s >= 0.45).sum())),
        )
    )
    agg["std_mood_valence"] = agg["std_mood_valence"].fillna(0.0)
    return agg


def load_and_score_survey(csv_path: str = "data/survey_responses.csv") -> pd.DataFrame:
    df = pd.read_csv(csv_path)

    # Standardize column lookup by prefix/substring matching so minor Google Form edits don't break
    col_map = {}
    for col in df.columns:
        low = col.lower()
        if "participant id" in low:
            col_map[col] = "participant_id"
        elif "session id" in low:
            col_map[col] = "session_id"
        elif "session round" in low:
            col_map[col] = "session_round"
        elif "condition code" in low:
            col_map[col] = "condition_code"
    df = df.rename(columns=col_map)

    # Map blinded condition codes to experimental conditions
    df["condition"] = df["condition_code"].map(
        {"Version A": "controlled", "Version B": "appraisal"}
    )

    # Identify numeric Likert columns by section topic
    animacy_cols = [
        c for c in df.columns
        if any(k in c.lower() for k in ["dead vs. alive", "stagnant vs. lively", "mechanical vs. organic", "inert vs. interactive", "apathetic vs. responsive"])
    ]
    emotion_cols = [
        c for c in df.columns
        if any(k in c.lower() for k in ["emotional expressions", "reacted emotionally", "emotional tone enriched"])
    ]
    personality_cols = [
        c for c in df.columns
        if any(k in c.lower() for k in ["recognizable personality", "personality felt coherent", "personality stayed steady"])
    ]
    believability_cols = [
        c for c in df.columns
        if any(k in c.lower() for k in ["believable conversational partner", "grounded in what had happened"])
    ] + emotion_cols + personality_cols

    # Single-item dynamics & autonomy/consistency measures
    consistency_col = next((c for c in df.columns if "changed smoothly" in c.lower()), None)
    explainability_col = next((c for c in df.columns if "made logical sense" in c.lower()), None)
    autonomy_col = next((c for c in df.columns if "own internal goals" in c.lower()), None)
    predictability_tension_col = next((c for c in df.columns if "slightly less predictable" in c.lower()), None)

    df["animacy_score"] = df[animacy_cols].mean(axis=1)
    df["emotion_subscale"] = df[emotion_cols].mean(axis=1)
    df["personality_subscale"] = df[personality_cols].mean(axis=1)
    df["believability_overall"] = df[believability_cols].mean(axis=1)

    if consistency_col:
        df["perceived_consistency"] = pd.to_numeric(df[consistency_col], errors="coerce")
    if explainability_col:
        df["causal_explainability"] = pd.to_numeric(df[explainability_col], errors="coerce")
    if autonomy_col:
        df["perceived_autonomy"] = pd.to_numeric(df[autonomy_col], errors="coerce")
    if predictability_tension_col:
        df["autonomy_predictability_tension"] = pd.to_numeric(df[predictability_tension_col], errors="coerce")

    return df


def run_paired_comparison(merged: pd.DataFrame, metric: str) -> None:
    piv = merged.pivot(index="participant_id", columns="condition", values=metric).dropna()
    if len(piv) < 2 or "controlled" not in piv or "appraisal" not in piv:
        print(f"  {metric}: insufficient paired data (n={len(piv)})")
        return

    ctrl = piv["controlled"].to_numpy()
    appr = piv["appraisal"].to_numpy()
    diff = appr - ctrl

    t_stat, p_val = stats.ttest_rel(appr, ctrl)
    # Cohen's dz for paired samples
    dz = diff.mean() / diff.std(ddof=1) if diff.std(ddof=1) > 0 else 0.0

    print(
        f"  {metric:<26} | n={len(piv):2d} | "
        f"Controlled={ctrl.mean():.2f} (SD={ctrl.std(ddof=1):.2f}) | "
        f"Appraisal={appr.mean():.2f} (SD={appr.std(ddof=1):.2f}) | "
        f"t={t_stat:+.2f}, p={p_val:.4f}, dz={dz:+.2f}"
    )


def main() -> None:
    telemetry = load_turn_telemetry("logs/turns.jsonl")
    survey = load_and_score_survey("data/survey_responses.csv")

    merged = pd.merge(
        survey,
        telemetry,
        on=["session_id", "condition"],
        how="left",
    )

    out_path = Path("data/merged_study_results.csv")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(out_path, index=False)
    print(f"Saved merged dataset ({len(merged)} rows) to {out_path}\n")

    print("=== 1. Paired Condition Comparisons (Appraisal vs. Controlled) ===")
    metrics = [
        "believability_overall",
        "emotion_subscale",
        "personality_subscale",
        "animacy_score",
        "perceived_consistency",
        "causal_explainability",
        "perceived_autonomy",
        "mean_emotion_delta",
        "large_shift_count",
    ]
    for m in metrics:
        if m in merged.columns:
            run_paired_comparison(merged, m)

    print("\n=== 2. Autonomy vs. Consistency Trade-Off Check (Appraisal Condition) ===")
    appr_df = merged[merged["condition"] == "appraisal"].dropna(
        subset=["perceived_autonomy", "perceived_consistency"]
    )
    if len(appr_df) >= 3:
        r_subj, p_subj = stats.pearsonr(
            appr_df["perceived_autonomy"], appr_df["perceived_consistency"]
        )
        print(
            f"  Perceived Autonomy vs. Perceived Consistency: r={r_subj:+.3f}, p={p_subj:.4f} (n={len(appr_df)})"
        )
        if "mean_emotion_delta" in appr_df.columns and appr_df["mean_emotion_delta"].notna().sum() >= 3:
            sub = appr_df.dropna(subset=["mean_emotion_delta"])
            r_obj, p_obj = stats.pearsonr(sub["perceived_autonomy"], sub["mean_emotion_delta"])
            print(
                f"  Perceived Autonomy vs. Objective Mean Delta:  r={r_obj:+.3f}, p={p_obj:.4f} (n={len(sub)})"
            )
    else:
        print("  Need at least 3 appraisal responses to compute autonomy-consistency correlation.")

    # Comparative debrief summary ("More Alive" forced choice)
    alive_col = next((c for c in merged.columns if "felt more 'alive' overall" in c.lower()), None)
    if alive_col:
        debrief = merged[merged[alive_col].notna()][
            ["participant_id", "session_round", "condition", alive_col]
        ]
        if not debrief.empty:
            print("\n=== 3. Comparative 'More Alive' Debrief Choices ===")
            print(debrief.to_string(index=False))


if __name__ == "__main__":
    main()