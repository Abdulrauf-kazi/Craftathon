from __future__ import annotations

import base64
from pathlib import Path
from typing import Any, Dict, List

import cv2
import numpy as np


_HOG = cv2.HOGDescriptor()
_HOG.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())


def _encode_preview_frame(frame: np.ndarray) -> str:
    ok, buffer = cv2.imencode(".jpg", frame)
    if not ok:
        return ""
    return base64.b64encode(buffer.tobytes()).decode("ascii")


def _preprocess_frame(frame: np.ndarray, target_size: tuple[int, int] = (320, 180)) -> np.ndarray:
    resized = cv2.resize(frame, target_size, interpolation=cv2.INTER_AREA)
    # Normalize to [0, 1] for stable feature extraction.
    return resized.astype(np.float32) / 255.0


def _detect_humans(frame_bgr: np.ndarray) -> int:
    small = cv2.resize(frame_bgr, (320, 180), interpolation=cv2.INTER_AREA)
    boxes, _weights = _HOG.detectMultiScale(
        small,
        winStride=(8, 8),
        padding=(8, 8),
        scale=1.05,
    )
    return int(len(boxes))


def _decode_preview_frame(image_data: str) -> np.ndarray | None:
    if not image_data:
        return None

    try:
        raw = base64.b64decode(image_data)
    except Exception:
        return None

    arr = np.frombuffer(raw, dtype=np.uint8)
    frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    return frame


def infer_frame_metadata_from_previews(frames: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    metadata: List[Dict[str, Any]] = []
    previous = None
    previous_hist = None

    for item in frames:
        frame_bgr = _decode_preview_frame(item.get("image_data", ""))
        if frame_bgr is None:
            continue

        normalized = _preprocess_frame(frame_bgr)
        gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
        brightness = float(np.mean(gray) / 255.0)
        edges = cv2.Canny(gray, 80, 160)
        edge_density = float(np.count_nonzero(edges) / edges.size)

        hist = cv2.calcHist([gray], [0], None, [32], [0, 256]).flatten()
        hist = hist / (np.sum(hist) + 1e-8)

        if previous is None:
            motion = 0.5
            scene_change = 0.35
            scene_change_bool = False
            visual_variation = 0.25
        else:
            diff = float(np.mean(np.abs(normalized - previous)))
            motion = min(1.0, diff * 3.3)
            scene_change = min(1.0, diff * 5.2)
            scene_change_bool = bool(scene_change > 0.6)
            if previous_hist is None:
                visual_variation = scene_change
            else:
                visual_variation = float(min(1.0, np.sum(np.abs(hist - previous_hist)) * 0.5))

        pacing_score = float(min(1.0, motion * 0.6 + scene_change * 0.4))
        attention_drop_risk = float(
            min(
                1.0,
                max(
                    0.0,
                    (1.0 - motion) * 0.42
                    + (1.0 - visual_variation) * 0.32
                    + (1.0 - scene_change) * 0.2
                    + max(0.0, brightness - 0.8) * 0.06,
                ),
            )
        )

        metadata.append(
            {
                "timestamp": round(float(item.get("timestamp", 0.0)), 2),
                "frame_id": int(item.get("frame_id", len(metadata))),
                "scene_change": scene_change_bool,
                "motion_score": round(motion, 4),
                "brightness_score": round(brightness, 4),
                "edge_density": round(float(edge_density), 4),
                "human_count": _detect_humans(frame_bgr),
                "pacing_score": round(pacing_score, 4),
                "visual_variation_score": round(visual_variation, 4),
                "attention_drop_risk": round(attention_drop_risk, 4),
            }
        )

        previous = normalized
        previous_hist = hist

    return metadata


def extract_video_frames_and_features(
    video_path: Path,
    max_preview_frames: int = 120,
) -> Dict[str, Any]:
    capture = cv2.VideoCapture(str(video_path))
    if not capture.isOpened():
        raise ValueError(f"Unable to decode video: {video_path.name}")

    source_fps = float(capture.get(cv2.CAP_PROP_FPS) or 24.0)
    if source_fps <= 0:
        source_fps = 24.0

    total_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    duration_seconds = round((total_frames / source_fps) if total_frames else 0.0, 2)

    processed_fps = float(min(max(int(round(source_fps)), 1), 30))
    frame_interval = max(1, int(round(source_fps / processed_fps)))

    sampled_frames: List[Dict[str, Any]] = []
    frame_metadata: List[Dict[str, Any]] = []
    raw_features: List[Dict[str, float]] = []

    previous = None
    previous_hist = None
    frame_index = 0
    processed_count = 0

    while True:
        ok, frame = capture.read()
        if not ok:
            break

        if frame_index % frame_interval != 0:
            frame_index += 1
            continue

        timestamp = frame_index / source_fps
        normalized = _preprocess_frame(frame)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        brightness = float(np.mean(gray) / 255.0)
        edges = cv2.Canny(gray, 80, 160)
        edge_density = float(np.count_nonzero(edges) / edges.size)

        hist = cv2.calcHist([gray], [0], None, [32], [0, 256]).flatten()
        hist = hist / (np.sum(hist) + 1e-8)

        if previous is None:
            motion = 0.5
            scene_change = 0.35
            repetitive = 0.2
            scene_change_bool = False
            visual_variation = 0.25
        else:
            diff = float(np.mean(np.abs(normalized - previous)))
            motion = min(1.0, diff * 3.3)
            scene_change = min(1.0, diff * 5.2)
            repetitive = max(0.0, 1.0 - (motion * 1.3))
            scene_change_bool = bool(scene_change > 0.6)

            if previous_hist is None:
                visual_variation = scene_change
            else:
                visual_variation = float(min(1.0, np.sum(np.abs(hist - previous_hist)) * 0.5))

        pacing_score = float(min(1.0, motion * 0.6 + scene_change * 0.4))
        # High risk when motion/variation are low and scene does not evolve.
        attention_drop_risk = float(
            min(
                1.0,
                max(
                    0.0,
                    (1.0 - motion) * 0.42
                    + (1.0 - visual_variation) * 0.32
                    + (1.0 - scene_change) * 0.2
                    + max(0.0, brightness - 0.8) * 0.06,
                ),
            )
        )

        human_count = _detect_humans(frame)

        raw_features.append(
            {
                "time": timestamp,
                "motion": round(motion, 4),
                "scene_change": round(scene_change, 4),
                "repetitive": round(repetitive, 4),
            }
        )

        frame_metadata.append(
            {
                "timestamp": round(timestamp, 2),
                "frame_id": processed_count,
                "scene_change": scene_change_bool,
                "motion_score": round(motion, 4),
                "brightness_score": round(brightness, 4),
                "edge_density": round(float(edge_density), 4),
                "human_count": human_count,
                "pacing_score": round(pacing_score, 4),
                "visual_variation_score": round(visual_variation, 4),
                "attention_drop_risk": round(attention_drop_risk, 4),
            }
        )

        if len(sampled_frames) < max_preview_frames:
            preview = cv2.resize(frame, (160, 90), interpolation=cv2.INTER_AREA)
            sampled_frames.append(
                {
                    "frame_id": processed_count,
                    "timestamp": round(timestamp, 2),
                    "image_data": _encode_preview_frame(preview),
                    "width": 160,
                    "height": 90,
                }
            )

        previous = normalized
        previous_hist = hist
        processed_count += 1
        frame_index += 1

    capture.release()

    # Aggregate frame-level features into per-second features for the attention pipeline.
    buckets: Dict[int, Dict[str, float]] = {}
    counts: Dict[int, int] = {}

    for item in raw_features:
        second = int(item["time"])
        if second not in buckets:
            buckets[second] = {"motion": 0.0, "scene_change": 0.0, "repetitive": 0.0}
            counts[second] = 0

        buckets[second]["motion"] += item["motion"]
        buckets[second]["scene_change"] += item["scene_change"]
        buckets[second]["repetitive"] += item["repetitive"]
        counts[second] += 1

    second_level_features: List[Dict[str, float]] = []
    for second in sorted(buckets.keys()):
        count = max(1, counts[second])
        second_level_features.append(
            {
                "time": second,
                "motion": round(buckets[second]["motion"] / count, 3),
                "scene_change": round(buckets[second]["scene_change"] / count, 3),
                "repetitive": round(buckets[second]["repetitive"] / count, 3),
            }
        )

    return {
        "frames": sampled_frames,
        "frame_metadata": frame_metadata,
        "features": second_level_features,
        "meta": {
            "duration_seconds": duration_seconds,
            "source_fps": round(source_fps, 2),
            "processed_fps": round(processed_fps, 2),
            "processed_frames": processed_count,
            "sampled_frames": len(sampled_frames),
            "frame_width": width,
            "frame_height": height,
        },
    }
