from app.utils.validators import is_valid_instagram_reel_url, normalize_instagram_reel_url, sanitize_url


def test_valid_reel_url():
    assert is_valid_instagram_reel_url("https://www.instagram.com/reel/ABC123xyz/")


def test_valid_reel_url_without_www():
    assert is_valid_instagram_reel_url("https://instagram.com/reel/ABC123xyz")


def test_invalid_non_reel_url():
    assert not is_valid_instagram_reel_url("https://www.instagram.com/p/ABC123xyz/")


def test_invalid_domain():
    assert not is_valid_instagram_reel_url("https://evil.com/reel/ABC123xyz/")


def test_sanitize_url_strips_spaces():
    raw = "  https://www.instagram.com/reel/ABC123xyz/ \n"
    assert sanitize_url(raw) == "https://www.instagram.com/reel/ABC123xyz/"


def test_normalize_reel_url_removes_query():
    raw = "https://www.instagram.com/reel/ABC123xyz/?igsh=abc=="
    assert normalize_instagram_reel_url(raw) == "https://www.instagram.com/reel/ABC123xyz/"
