from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, UploadFile

from models.schemas import AnalysisResponse, FeedbackRequest
from services.attention_service import get_analysis, save_feedback

router = APIRouter(tags=["analysis"])

UPLOADS_DIR = Path(__file__).resolve().parents[1] / "data" / "uploads"


@router.get("/analysis", response_model=AnalysisResponse)
def read_analysis() -> AnalysisResponse:
    return get_analysis()


@router.post("/upload")
async def upload_video(file: UploadFile = File(...)) -> dict:
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    job_id = str(uuid4())

    # Save the uploaded file to support future real processing pipelines.
    target_path = UPLOADS_DIR / f"{job_id}_{file.filename}"
    content = await file.read()
    target_path.write_bytes(content)

    return {
        "job_id": job_id,
        "status": "processing",
        "message": "Video received. Simulating AI analysis...",
        "filename": file.filename,
    }


@router.post("/feedback")
def submit_feedback(payload: FeedbackRequest) -> dict:
    saved = save_feedback(payload.timestamp, payload.feedback)
    return {"status": "ok", "saved": saved}
