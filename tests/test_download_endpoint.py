from fastapi.testclient import TestClient

from app.main import app


def test_download_endpoint_success(monkeypatch):
    def fake_public(_: str) -> bool:
        return True

    def fake_download(_: str) -> dict:
        return {
            "token": "test-token",
            "file_name": "test.mp4",
            "file_path": "/tmp/test.mp4",
            "size": 1024,
        }

    monkeypatch.setattr("app.routes.download.check_reel_public", fake_public)
    monkeypatch.setattr("app.routes.download.download_reel", fake_download)

    with TestClient(app) as client:
        response = client.post(
            "/download",
            json={"url": "https://www.instagram.com/reel/ABC123xyz/"},
        )

    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Reel processed successfully."
    assert data["download_url"] == "/download/file/test-token"


def test_download_succeeds_when_public_check_is_inconclusive(monkeypatch):
    def fake_public(_: str) -> bool:
        return False

    def fake_download(_: str) -> dict:
        return {
            "token": "public-token",
            "file_name": "public.mp4",
            "file_path": "/tmp/public.mp4",
            "size": 2048,
        }

    monkeypatch.setattr("app.routes.download.check_reel_public", fake_public)
    monkeypatch.setattr("app.routes.download.download_reel", fake_download)

    with TestClient(app) as client:
        response = client.post(
            "/download",
            json={"url": "https://www.instagram.com/reel/ABC123xyz/?igsh=abc=="},
        )

    assert response.status_code == 200
    data = response.json()
    assert data["download_url"] == "/download/file/public-token"
