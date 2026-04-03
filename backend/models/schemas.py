from typing import Any, List, Literal, Tuple

from pydantic import BaseModel, Field


class AttentionPoint(BaseModel):
    time: int
    score: float = Field(ge=0, le=1)


class DropSegment(BaseModel):
    start: int
    end: int
    reason: str
    suggestion: str
    confidence: float = Field(ge=0, le=1)


class Insight(BaseModel):
    type: str
    description: str
    time_range: Tuple[int, int]


class FrameRecord(BaseModel):
    frame_id: int
    timestamp: float
    image_data: str
    width: int
    height: int


class FrameMetadataRecord(BaseModel):
    timestamp: float
    frame_id: int
    scene_change: bool
    motion_score: float = Field(ge=0, le=1)
    brightness_score: float = Field(ge=0, le=1)
    edge_density: float = Field(ge=0, le=1)
    human_count: int = Field(ge=0)
    pacing_score: float = Field(ge=0, le=1)
    visual_variation_score: float = Field(ge=0, le=1)
    attention_drop_risk: float = Field(ge=0, le=1)


class ProcessingSummary(BaseModel):
    duration_seconds: float
    source_fps: float
    processed_fps: float
    processed_frames: int
    sampled_frames: int
    frame_width: int | None = None
    frame_height: int | None = None


class ProcessingFramesResponse(BaseModel):
    job_id: str | None
    frames: List[FrameRecord]
    frame_metadata: List[FrameMetadataRecord]
    processing_summary: ProcessingSummary | None


class AnalysisResponse(BaseModel):
    video_url: str
    attention_scores: List[AttentionPoint]
    drops: List[DropSegment]
    insights: List[Insight]
    summary: str
    processing_summary: ProcessingSummary | None = None


class FeedbackRequest(BaseModel):
    timestamp: int
    feedback: Literal["accurate", "not_accurate"]


class UploadResponse(BaseModel):
    job_id: str
    status: str
    message: str
    filename: str
    analysis_ready: bool


class ChatRequest(BaseModel):
    question: str
    timestamp: int | None = None
    job_id: str | None = None


class ChatResponse(BaseModel):
    answer: str
    confidence: float = Field(ge=0, le=1)
    evidence: List[str] = Field(default_factory=list)
    context: dict[str, Any] = Field(default_factory=dict)
