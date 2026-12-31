
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import uuid
import shutil

app = FastAPI(title="AI Dubbing Studio")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.get("/")
def home():
    return {
        "status": "online",
        "message": "AI Dubbing Backend is running"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/api/dubbing")
async def upload_video(
    video: UploadFile = File(...),
    source_language: str = Form("auto"),
    target_language: str = Form("bn")
):
    allowed = {".mp4", ".mov", ".mkv", ".webm"}
    extension = Path(video.filename).suffix.lower()

    if extension not in allowed:
        raise HTTPException(
            status_code=400,
            detail="Unsupported video format"
        )

    job_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{job_id}{extension}"

    try:
        with file_path.open("wb") as output:
            shutil.copyfileobj(video.file, output)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Video upload failed"
        )

    return {
        "job_id": job_id,
        "status": "uploaded",
        "message": "Video received. AI dubbing engine is not connected yet.",
        "source_language": source_language,
        "target_language": target_language
    }
