from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.history import DownloadHistory
from app.security import limiter
from app.services.downloader import DownloadError, check_reel_public, cleanup_old_files, download_reel
from app.utils.validators import is_valid_instagram_reel_url, normalize_instagram_reel_url, sanitize_url

router = APIRouter()


class DownloadRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=1000)


@router.post("/download")
@limiter.limit("5/minute")
async def create_download(payload: DownloadRequest, request: Request, db: Session = Depends(get_db)):
    cleanup_old_files()

    raw_url = sanitize_url(payload.url)
    url = normalize_instagram_reel_url(raw_url)
    if not is_valid_instagram_reel_url(url):
        history = DownloadHistory(url=url, status="failed", error_message="Invalid Instagram Reel URL")
        db.add(history)
        db.commit()
        raise HTTPException(status_code=400, detail="Invalid Instagram Reel URL format.")

    is_public = check_reel_public(url)
    try:
        result = download_reel(url)
    except DownloadError as exc:
        if not is_public and any(
            token in str(exc).lower()
            for token in ("private", "inaccessible", "login", "permission", "not available")
        ):
            history = DownloadHistory(
                url=url,
                status="failed",
                error_message="Private or inaccessible reel",
            )
            db.add(history)
            db.commit()
            raise HTTPException(status_code=403, detail="Reel appears private or inaccessible.") from exc

        history = DownloadHistory(url=url, status="failed", error_message=str(exc))
        db.add(history)
        db.commit()
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    history = DownloadHistory(
        url=url,
        status="success",
        file_name=result["file_name"],
        file_path=result["file_path"],
    )
    db.add(history)
    db.commit()

    return {
        "message": "Reel processed successfully.",
        "file_name": result["file_name"],
        "download_url": f"/download/file/{result['token']}",
    }


@router.get("/download/file/{token}")
@limiter.limit("20/minute")
async def download_file(token: str, request: Request):
    cleanup_old_files()
    safe_token = "".join(ch for ch in token if ch.isalnum() or ch == "-")
    file_candidates = list(Path("tmp_downloads").glob(f"{safe_token}.*"))
    if not file_candidates:
        raise HTTPException(status_code=404, detail="File not found or expired.")

    file_path = file_candidates[0].resolve()
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found or expired.")

    return FileResponse(
        path=str(file_path),
        media_type="video/mp4",
        filename=file_path.name,
    )


@router.get("/history")
@limiter.limit("30/minute")
async def get_history(request: Request, db: Session = Depends(get_db)):
    records = db.query(DownloadHistory).order_by(desc(DownloadHistory.created_at)).limit(50).all()
    return [
        {
            "id": row.id,
            "url": row.url,
            "status": row.status,
            "file_name": row.file_name,
            "error_message": row.error_message,
            "created_at": row.created_at.isoformat(),
        }
        for row in records
    ]
