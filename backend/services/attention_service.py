from __future__ import annotations

import json
import math
import random
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from models.schemas import (
    AnalysisResponse,
    AttentionPoint,
    ChatResponse,
    DropSegment,
    FrameMetadataRecord,
    FrameRecord,
    Insight,
    ProcessingFramesResponse,
    ProcessingSummary,
)
from services.video_processing_service import extract_video_frames_and_features
from services.video_processing_service import infer_frame_metadata_from_previews

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
ANALYSIS_FILE = DATA_DIR / "analysis.json"
FEEDBACK_FILE = DATA_DIR / "feedback.json"
PROCESSING_DIR = DATA_DIR / "processing"
LATEST_JOB_FILE = DATA_DIR / "latest_job.json"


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


def _persist_processing_payload(job_id: str, payload: Dict[str, Any]) -> None:
    PROCESSING_DIR.mkdir(parents=True, exist_ok=True)
    target = PROCESSING_DIR / f"{job_id}.json"
    target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    LATEST_JOB_FILE.write_text(json.dumps({"job_id": job_id}, indent=2), encoding="utf-8")


def _load_processing_payload(job_id: str) -> Dict[str, Any] | None:
    target = PROCESSING_DIR / f"{job_id}.json"
    if not target.exists():
        return None
    return json.loads(target.read_text(encoding="utf-8"))


def _latest_job_id() -> str | None:
    if LATEST_JOB_FILE.exists():
        payload = json.loads(LATEST_JOB_FILE.read_text(encoding="utf-8"))
        job_id = payload.get("job_id")
        if job_id:
            return job_id

    if PROCESSING_DIR.exists():
        candidates = sorted(PROCESSING_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        if candidates:
            return candidates[0].stem

    return None


def _load_from_json() -> AnalysisResponse | None:
    if not ANALYSIS_FILE.exists():
        return None

    payload = json.loads(ANALYSIS_FILE.read_text(encoding="utf-8"))
    return AnalysisResponse.model_validate(payload)


def analyze_uploaded_video(job_id: str, video_path: Path, video_url: str, filename: str) -> AnalysisResponse:
    processing = extract_video_frames_and_features(video_path)
    features = processing["features"]

    if not features:
        features = _synthesize_features(duration=45)

    analysis = _build_analysis(features=features, video_url=video_url)
    analysis.processing_summary = ProcessingSummary.model_validate(processing["meta"])

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    ANALYSIS_FILE.write_text(analysis.model_dump_json(indent=2), encoding="utf-8")

    _persist_processing_payload(
        job_id,
        {
            "job_id": job_id,
            "filename": filename,
            "video_url": video_url,
            "created_at": datetime.utcnow().isoformat() + "Z",
            "analysis": analysis.model_dump(mode="json"),
            "frames": processing["frames"],
            "frame_metadata": processing.get("frame_metadata", []),
            "processing_summary": processing["meta"],
        },
    )

    return analysis


def get_analysis(job_id: str | None = None) -> AnalysisResponse:
    selected_job_id = job_id or _latest_job_id()
    if selected_job_id:
        payload = _load_processing_payload(selected_job_id)
        if payload and payload.get("analysis"):
            return AnalysisResponse.model_validate(payload["analysis"])

    loaded = _load_from_json()
    if loaded:
        return loaded

    features = _synthesize_features(duration=65)
    return _build_analysis(
        features=features,
        video_url="https://storage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
    )


def get_frame_records(job_id: str | None = None) -> ProcessingFramesResponse:
    selected_job_id = job_id or _latest_job_id()
    if not selected_job_id:
        return ProcessingFramesResponse(job_id=None, frames=[], frame_metadata=[], processing_summary=None)

    payload = _load_processing_payload(selected_job_id)
    if not payload:
        return ProcessingFramesResponse(
            job_id=selected_job_id,
            frames=[],
            frame_metadata=[],
            processing_summary=None,
        )

    if not payload.get("frame_metadata") and payload.get("frames"):
        payload["frame_metadata"] = infer_frame_metadata_from_previews(payload.get("frames", []))
        target = PROCESSING_DIR / f"{selected_job_id}.json"
        target.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    frames = [FrameRecord.model_validate(item) for item in payload.get("frames", [])]
    frame_metadata = [
        FrameMetadataRecord.model_validate(item) for item in payload.get("frame_metadata", [])
    ]
    summary_payload = payload.get("processing_summary")
    summary = ProcessingSummary.model_validate(summary_payload) if summary_payload else None

    return ProcessingFramesResponse(
        job_id=selected_job_id,
        frames=frames,
        frame_metadata=frame_metadata,
        processing_summary=summary,
    )


def answer_analysis_question(question: str, timestamp: int | None = None, job_id: str | None = None) -> ChatResponse:
    analysis = get_analysis(job_id=job_id)
    q = question.strip().lower()
    evidence: List[str] = []

    if timestamp is not None:
        nearest = min(analysis.attention_scores, key=lambda item: abs(item.time - timestamp))
        answer = (
            f"At around {nearest.time}s, attention is {nearest.score:.2f}. "
            f"This indicates {'high' if nearest.score > 0.7 else 'moderate' if nearest.score > 0.4 else 'low'} engagement."
        )
        evidence.append(f"Nearest attention point: t={nearest.time}, score={nearest.score:.2f}")
        return ChatResponse(answer=answer, confidence=0.78, evidence=evidence, context={"timestamp": timestamp})

    if "why" in q and ("drop" in q or "low" in q):
        if analysis.drops:
            largest = max(analysis.drops, key=lambda d: d.end - d.start)
            answer = (
                f"The strongest drop is between {largest.start}s and {largest.end}s. "
                f"Primary reason: {largest.reason}. Suggested action: {largest.suggestion}"
            )
            evidence.append(
                f"Largest drop window: {largest.start}-{largest.end}s, confidence={largest.confidence:.2f}"
            )
            return ChatResponse(answer=answer, confidence=0.86, evidence=evidence, context={"drop": largest.model_dump()})

        return ChatResponse(
            answer="No major drop was detected in this analysis. Attention appears relatively stable.",
            confidence=0.71,
            evidence=["No drop segments found in analysis payload."],
            context={},
        )

    if "summary" in q or "overall" in q:
        return ChatResponse(
            answer=analysis.summary,
            confidence=0.84,
            evidence=[f"Summary derived from {len(analysis.attention_scores)} time points."],
            context={},
        )

    avg = sum(point.score for point in analysis.attention_scores) / max(1, len(analysis.attention_scores))
    answer = (
        "This video shows "
        f"{'strong' if avg > 0.7 else 'mixed' if avg > 0.45 else 'weak'} audience attention overall "
        f"with an average score of {avg:.2f}. Ask about drops, summary, or a timestamp for detail."
    )
    evidence.append(f"Average score across timeline: {avg:.2f}")
    return ChatResponse(answer=answer, confidence=0.74, evidence=evidence, context={"average_score": round(avg, 3)})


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
