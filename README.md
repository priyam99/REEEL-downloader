# Instagram Reel Downloader (FastAPI)

Production-ready web application to download Instagram Reels only from publicly accessible links or content you own, with safeguards aligned to Instagram Terms of Service.

## Features
- Validate Instagram Reel URL input
- Verify reel accessibility before download
- Download using `yt-dlp`
- Return secure download link for processed files
- Save download history in SQLite
- Handle invalid/private/inaccessible reel errors
- Auto-clean temporary files older than 1 hour
- Security controls: rate limits, URL sanitization, and file-size cap
- Responsive frontend with loader and clear status messages

## Project Structure
```text
app/
  main.py
  database.py
  security.py
  routes/
    download.py
  services/
    downloader.py
  models/
    history.py
  utils/
    validators.py
  templates/
    index.html
  static/
    style.css
    app.js
tests/
  test_validators.py
  test_download_endpoint.py
requirements.txt
Dockerfile
README.md
```

## Prerequisites
- Python 3.11+ (3.12 recommended)
- `ffmpeg` installed on host (required by `yt-dlp` merges)

## Local Setup
1. Create and activate a virtual environment.
```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate
```

2. Install dependencies.
```bash
pip install -r requirements.txt
```

3. Run the app.
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

4. Open:
- App: `http://localhost:8000`
- Health: `http://localhost:8000/health`
- History: `http://localhost:8000/history`

## API Endpoints
- `POST /download`
  - Body: `{"url":"https://www.instagram.com/reel/<id>/"}`  
  - Returns download metadata and `download_url`
- `GET /download/file/{token}`
  - Streams the downloaded reel file
- `GET /history`
  - Returns latest 50 download records
- `GET /health`
  - Health check endpoint

## Tests
Run:
```bash
pytest -q
```

Includes:
- Unit tests for URL validation and sanitization
- Integration-style test for `POST /download` with mocked downloader behavior

## Docker
Build:
```bash
docker build -t reel-downloader:latest .
```

Run:
```bash
docker run --rm -p 8000:8000 reel-downloader:latest
```

## Deployment Guide
### Render
1. Create a new Web Service from the repository.
2. Environment:
   - Runtime: Docker (or Python)
   - Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. Set persistent disk if you need retained SQLite/history over restarts.
4. Deploy and verify `/health`.

### Railway
1. Create new project from your repo.
2. Use Dockerfile deploy or set start command:
   - `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. Add volume for SQLite persistence if required.
4. Deploy and test `/health`.

## Terms and Copyright Disclaimer
This tool must be used only for:
- Publicly accessible Instagram Reels
- Content you own or have explicit permission to download

Users are responsible for compliance with Instagram Terms of Service, local law, and copyright rules.
