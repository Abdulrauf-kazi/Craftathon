from typing import List, Literal, Tuple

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


class AnalysisResponse(BaseModel):
    video_url: str
    attention_scores: List[AttentionPoint]
    drops: List[DropSegment]
    insights: List[Insight]
    summary: str


class FeedbackRequest(BaseModel):
    timestamp: int
    feedback: Literal["accurate", "not_accurate"]
