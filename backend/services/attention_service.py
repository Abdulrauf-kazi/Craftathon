from __future__ import annotations

import json
import math
import random
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from models.schemas import AnalysisResponse, AttentionPoint, DropSegment, Insight

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
ANALYSIS_FILE = DATA_DIR / "analysis.json"
FEEDBACK_FILE = DATA_DIR / "feedback.json"


def _score_from_features(motion: float, scene_change: float, repetitive: float, t: int) -> float:
    """Rule-based scoring: low motion and repetition reduce attention, scene changes increase it."""
    base = 0.66
    score = base

    if motion < 0.3:
        score -= 0.25
    elif motion > 0.7:
        score += 0.1

    if scene_change > 0.7:
        score += 0.2
    elif scene_change < 0.2:
        score -= 0.08

    score -= repetitive * 0.12

    wave = 0.08 * math.sin(t / 3)
    score += wave

    return max(0.05, min(0.99, round(score, 2)))


def generate_suggestions(features: Dict[str, float]) -> List[Dict[str, Any]]:
    suggestions: List[Dict[str, Any]] = []

    if features["motion"] < 0.3:
        suggestions.append(
            {
                "reason": "low motion",
                "suggestion": "Increase pacing with more visual movement or camera transitions.",
                "type": "too_slow",
                "confidence": 0.82,
            }
        )

    if features["scene_change"] < 0.2:
        suggestions.append(
            {
                "reason": "weak visual hook",
                "suggestion": "Add a stronger opening visual within the first 5 seconds.",
                "type": "hook_weak",
                "confidence": 0.76,
            }
        )

    if features["repetitive"] > 0.6:
        suggestions.append(
            {
                "reason": "repetitive sequence",
                "suggestion": "Introduce variety in shot composition to reduce repetition.",
                "type": "repetitive",
                "confidence": 0.71,
            }
        )

    if not suggestions:
        suggestions.append(
            {
                "reason": "minor fluctuations",
                "suggestion": "Maintain current pacing and test alternate hooks for optimization.",
                "type": "stable",
                "confidence": 0.67,
            }
        )

    return suggestions


def _synthesize_features(duration: int = 60) -> List[Dict[str, float]]:
    random.seed(7)
    features: List[Dict[str, float]] = []

    for t in range(duration):
        low_motion_window = 12 <= t <= 20
        repetitive_window = 35 <= t <= 44

        motion = random.uniform(0.12, 0.28) if low_motion_window else random.uniform(0.35, 0.92)
        scene_change = random.uniform(0.05, 0.3) if t < 5 else random.uniform(0.2, 0.92)
        repetitive = random.uniform(0.65, 0.9) if repetitive_window else random.uniform(0.05, 0.5)

        features.append(
            {
                "time": t,
                "motion": round(motion, 2),
                "scene_change": round(scene_change, 2),
                "repetitive": round(repetitive, 2),
            }
        )

    return features


def _build_analysis(features: List[Dict[str, float]], video_url: str) -> AnalysisResponse:
    attention_scores: List[AttentionPoint] = []
    drops: List[DropSegment] = []
    insights: List[Insight] = []

    in_drop = False
    drop_start = 0
    drop_reason = ""
    drop_suggestion = ""
    drop_confidence = 0.0

    for item in features:
        t = int(item["time"])
        score = _score_from_features(item["motion"], item["scene_change"], item["repetitive"], t)
        attention_scores.append(AttentionPoint(time=t, score=score))

        local_suggestion = generate_suggestions(item)[0]

        if score < 0.4 and not in_drop:
            in_drop = True
            drop_start = t
            drop_reason = local_suggestion["reason"]
            drop_suggestion = local_suggestion["suggestion"]
            drop_confidence = local_suggestion["confidence"]

        if in_drop and (score >= 0.45 or t == features[-1]["time"]):
            drop_end = t
            drops.append(
                DropSegment(
                    start=drop_start,
                    end=drop_end,
                    reason=drop_reason,
                    suggestion=drop_suggestion,
                    confidence=round(float(drop_confidence), 2),
                )
            )
            insights.append(
                Insight(
                    type=drop_reason.replace(" ", "_"),
                    description=f"Attention dipped due to {drop_reason}.",
                    time_range=(drop_start, drop_end),
                )
            )
            in_drop = False

    if not drops:
        insights.append(
            Insight(
                type="stable_attention",
                description="No major drop detected. Attention remained relatively stable.",
                time_range=(0, len(features) - 1),
            )
        )

    if drops:
        biggest = max(drops, key=lambda d: d.end - d.start)
        summary = (
            f"Major attention drop between {biggest.start}-{biggest.end} seconds "
            f"due to {biggest.reason}."
        )
    else:
        summary = "Attention remains stable across most of the timeline with minor fluctuations."

    return AnalysisResponse(
        video_url=video_url,
        attention_scores=attention_scores,
        drops=drops,
        insights=insights,
        summary=summary,
    )


def _load_from_json() -> AnalysisResponse | None:
    if not ANALYSIS_FILE.exists():
        return None

    payload = json.loads(ANALYSIS_FILE.read_text(encoding="utf-8"))
    return AnalysisResponse.model_validate(payload)


def get_analysis() -> AnalysisResponse:
    loaded = _load_from_json()
    if loaded:
        return loaded

    features = _synthesize_features(duration=65)
    return _build_analysis(
        features=features,
        video_url="https://storage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
    )


def save_feedback(timestamp: int, feedback: str) -> Dict[str, Any]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    existing: List[Dict[str, Any]] = []
    if FEEDBACK_FILE.exists():
        existing = json.loads(FEEDBACK_FILE.read_text(encoding="utf-8"))

    item = {
        "timestamp": timestamp,
        "feedback": feedback,
        "created_at": datetime.utcnow().isoformat() + "Z",
    }
    existing.append(item)

    FEEDBACK_FILE.write_text(json.dumps(existing, indent=2), encoding="utf-8")
    return item
