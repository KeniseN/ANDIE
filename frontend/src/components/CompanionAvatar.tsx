// src/components/CompanionAvatar.tsx
import React from "react";
import { EmotionLabel } from "../types";

interface CompanionAvatarProps {
  emotion: EmotionLabel;
  intensity: number;
  moodValence: number;
}

const EMOTION_STYLES: Record<
  EmotionLabel,
  {
    label: string;
    bgTop: string;
    bgBottom: string;
    accent: string;
    browLeft: string;
    browRight: string;
    mouthPath: string;
    eyeScaleY: number;
  }
> = {
  neutral: {
    label: "Steady & Neutral",
    bgTop: "#E0F2FE",
    bgBottom: "#F1F5F9",
    accent: "#3B82F6",
    browLeft: "M 66 78 Q 78 74 90 78",
    browRight: "M 110 78 Q 122 74 134 78",
    mouthPath: "M 82 126 Q 100 130 118 126",
    eyeScaleY: 1,
  },
  attentive: {
    label: "Attentive",
    bgTop: "#EDE9FE",
    bgBottom: "#F5F3FF",
    accent: "#7C3AED",
    browLeft: "M 66 75 Q 78 71 90 77",
    browRight: "M 110 77 Q 122 71 134 75",
    mouthPath: "M 86 125 Q 100 128 114 125",
    eyeScaleY: 1.12,
  },
  encouraging: {
    label: "Encouraging",
    bgTop: "#DCFCE7",
    bgBottom: "#F0FDF4",
    accent: "#16A34A",
    browLeft: "M 66 74 Q 78 68 90 75",
    browRight: "M 110 75 Q 122 68 134 74",
    mouthPath: "M 78 122 Q 100 140 122 122",
    eyeScaleY: 1.05,
  },
  concerned: {
    label: "Concerned",
    bgTop: "#FEF3C7",
    bgBottom: "#FFFBEB",
    accent: "#D97706",
    browLeft: "M 66 82 Q 78 73 90 75",
    browRight: "M 110 75 Q 122 73 134 82",
    mouthPath: "M 83 130 Q 100 121 117 130",
    eyeScaleY: 0.95,
  },
  frustrated_with_task: {
    label: "Strained / Focused on Obstacle",
    bgTop: "#FEE2E2",
    bgBottom: "#FEF2F2",
    accent: "#DC2626",
    browLeft: "M 65 73 Q 78 78 90 83",
    browRight: "M 110 83 Q 122 78 135 73",
    mouthPath: "M 84 129 L 116 127",
    eyeScaleY: 0.85,
  },
  warm_welcoming: {
    label: "Warm & Welcoming",
    bgTop: "#FFEDD5",
    bgBottom: "#FFF7ED",
    accent: "#EA580C",
    browLeft: "M 66 73 Q 78 67 90 74",
    browRight: "M 110 74 Q 122 67 134 73",
    mouthPath: "M 77 121 Q 100 142 123 121",
    eyeScaleY: 1.08,
  },
};

export const CompanionAvatar: React.FC<CompanionAvatarProps> = ({
  emotion,
  intensity,
  moodValence,
}) => {
  const style = EMOTION_STYLES[emotion];
  const clampedIntensity = Math.max(0.15, Math.min(1, intensity));

  return (
    <div className="avatar-panel">
      <div
        className="avatar-stage"
        style={{
          background: `linear-gradient(180deg, ${style.bgTop} 0%, ${style.bgBottom} 100%)`,
          borderColor: style.accent,
        }}
      >
        <svg
          viewBox="0 0 200 200"
          className="avatar-svg"
          role="img"
          aria-label={`Companion avatar looking ${style.label}`}
        >
          {/* Subtle aura ring */}
          <circle
            cx="100"
            cy="100"
            r="78"
            fill="none"
            stroke={style.accent}
            strokeOpacity={0.18 + clampedIntensity * 0.25}
            strokeWidth="4"
          />

          {/* Companion head / chassis */}
          <rect
            x="46"
            y="46"
            width="108"
            height="108"
            rx="34"
            fill="#FFFFFF"
            stroke={style.accent}
            strokeWidth="3.5"
          />

          {/* Antenna / sensor */}
          <line
            x1="100"
            y1="46"
            x2="100"
            y2="24"
            stroke={style.accent}
            strokeWidth="3.5"
            strokeLinecap="round"
          />
          <circle cx="100" cy="20" r="6" fill={style.accent} />

          {/* Eyes */}
          <g transform={`translate(78, 98) scale(1, ${style.eyeScaleY})`}>
            <ellipse cx="0" cy="0" rx="8" ry="10" fill="#0F172A" />
            <circle cx="2.5" cy="-3" r="3" fill="#FFFFFF" />
          </g>
          <g transform={`translate(122, 98) scale(1, ${style.eyeScaleY})`}>
            <ellipse cx="0" cy="0" rx="8" ry="10" fill="#0F172A" />
            <circle cx="2.5" cy="-3" r="3" fill="#FFFFFF" />
          </g>

          {/* Eyebrows */}
          <path
            d={style.browLeft}
            fill="none"
            stroke="#0F172A"
            strokeWidth="3.5"
            strokeLinecap="round"
          />
          <path
            d={style.browRight}
            fill="none"
            stroke="#0F172A"
            strokeWidth="3.5"
            strokeLinecap="round"
          />

          {/* Mouth */}
          <path
            d={style.mouthPath}
            fill="none"
            stroke="#0F172A"
            strokeWidth="3.5"
            strokeLinecap="round"
          />
        </svg>
      </div>

      <div className="avatar-meta">
        <div className="emotion-badge" style={{ borderColor: style.accent }}>
          <span
            className="emotion-dot"
            style={{ backgroundColor: style.accent }}
          />
          <strong>{style.label}</strong>
        </div>
        <div className="meter-row">
          <span>Intensity</span>
          <span>{Math.round(clampedIntensity * 100)}%</span>
        </div>
        <div className="meter-bar">
          <div
            className="meter-fill"
            style={{
              width: `${clampedIntensity * 100}%`,
              backgroundColor: style.accent,
            }}
          />
        </div>
        <div className="meter-row">
          <span>Mood Valence</span>
          <span>{moodValence >= 0 ? `+${moodValence.toFixed(2)}` : moodValence.toFixed(2)}</span>
        </div>
      </div>
    </div>
  );
};