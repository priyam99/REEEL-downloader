import os
import time
import uuid
from pathlib import Path

import yt_dlp

DOWNLOAD_DIR = Path("tmp_downloads")
MAX_FILE_SIZE_BYTES = 100 * 1024 * 1024  # 100 MB
FILE_TTL_SECONDS = 60 * 60  # 1 hour

DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


class DownloadError(Exception):
    pass


def _extract_metadata(url: str) -> dict:
    ydl_opts = {
        "quiet": True,
        "skip_download": True,
        "noplaylist": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        return ydl.extract_info(url, download=False)


def check_reel_public(url: str) -> bool:
    try:
        _extract_metadata(url)
        return True
    except Exception:
        return False


def download_reel(url: str) -> dict:
    token = str(uuid.uuid4())
    outtmpl = str(DOWNLOAD_DIR / f"{token}.%(ext)s")

    ydl_opts = {
        "quiet": True,
        "noplaylist": True,
        "outtmpl": outtmpl,
        "format": "mp4/bestvideo+bestaudio/best",
        "merge_output_format": "mp4",
        "max_filesize": MAX_FILE_SIZE_BYTES,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            downloaded_path = Path(ydl.prepare_filename(info))
            if downloaded_path.suffix.lower() != ".mp4":
                mp4_path = downloaded_path.with_suffix(".mp4")
                if mp4_path.exists():
                    downloaded_path = mp4_path

        if not downloaded_path.exists():
            raise DownloadError("Downloaded file not found.")

        size = downloaded_path.stat().st_size
        if size > MAX_FILE_SIZE_BYTES:
            downloaded_path.unlink(missing_ok=True)
            raise DownloadError("File exceeds allowed size limit.")

        return {
            "token": token,
            "file_name": downloaded_path.name,
            "file_path": str(downloaded_path.resolve()),
            "size": size,
        }
    except yt_dlp.utils.DownloadError as exc:
        raise DownloadError(f"Download failed: {exc}") from exc
    except Exception as exc:
        raise DownloadError(f"Unexpected downloader error: {exc}") from exc


def cleanup_old_files() -> None:
    now = time.time()
    for file in DOWNLOAD_DIR.glob("*"):
        if not file.is_file():
            continue
        age = now - file.stat().st_mtime
        if age > FILE_TTL_SECONDS:
            try:
                os.remove(file)
            except OSError:
                continue
