import re
from urllib.parse import urlparse

INSTAGRAM_REEL_PATTERN = re.compile(
    r"^https?://(www\.)?instagram\.com/reel/[A-Za-z0-9_-]+/?(\?.*)?$",
    re.IGNORECASE,
)


def sanitize_url(url: str) -> str:
    # Strip control chars and spaces around the URL.
    return "".join(ch for ch in url.strip() if ch.isprintable())


def normalize_instagram_reel_url(url: str) -> str:
    clean_url = sanitize_url(url)
    parsed = urlparse(clean_url)
    path = parsed.path
    if not path.endswith("/"):
        path = f"{path}/"
    return f"{parsed.scheme}://{parsed.netloc}{path}"


def is_valid_instagram_reel_url(url: str) -> bool:
    clean_url = sanitize_url(url)
    if not INSTAGRAM_REEL_PATTERN.match(clean_url):
        return False

    parsed = urlparse(clean_url)
    host = parsed.netloc.lower()
    if host not in {"instagram.com", "www.instagram.com"}:
        return False
    if parsed.scheme not in {"http", "https"}:
        return False
    return True
