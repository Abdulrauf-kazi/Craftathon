from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, Query, Request, UploadFile

from models.schemas import (
    AnalysisResponse,
    ChatRequest,
    ChatResponse,
    FeedbackRequest,
    ProcessingFramesResponse,
    UploadResponse,
)
from services.attention_service import (
    analyze_uploaded_video,
    answer_analysis_question,
    get_analysis,
    get_frame_records,
    save_feedback,
)

router = APIRouter(tags=["analysis"])

UPLOADS_DIR = Path(__file__).resolve().parents[1] / "data" / "uploads"


@router.get("/analysis", response_model=AnalysisResponse)
def read_analysis(job_id: str | None = Query(default=None)) -> AnalysisResponse:
    return get_analysis(job_id=job_id)


@router.get("/processing/frames", response_model=ProcessingFramesResponse)
def read_processing_frames(job_id: str | None = Query(default=None)) -> ProcessingFramesResponse:
    return get_frame_records(job_id=job_id)


@router.post("/upload", response_model=UploadResponse)
async def upload_video(request: Request, file: UploadFile = File(...)) -> UploadResponse:
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    job_id = str(uuid4())

    target_path = UPLOADS_DIR / f"{job_id}_{Path(file.filename).name}"
    content = await file.read()
    target_path.write_bytes(content)

    base = str(request.base_url).rstrip("/")
    video_url = f"{base}/uploads/{target_path.name}"
    analyze_uploaded_video(job_id=job_id, video_path=target_path, video_url=video_url, filename=file.filename)

    return UploadResponse(
        job_id=job_id,
        status="completed",
        message="Video processed successfully.",
        filename=file.filename,
        analysis_ready=True,
    )


@router.post("/chat", response_model=ChatResponse)
def chat_with_analysis(payload: ChatRequest) -> ChatResponse:
    return answer_analysis_question(
        question=payload.question,
        timestamp=payload.timestamp,
        job_id=payload.job_id,
    )


@router.post("/feedback")
def submit_feedback(payload: FeedbackRequest) -> dict:
    saved = save_feedback(payload.timestamp, payload.feedback)
    return {"status": "ok", "saved": saved}
