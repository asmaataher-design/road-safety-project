import pandas as pd

from road_safety.cleaning import clean_news, clean_text


def test_clean_text_strips_html_entities_and_spaces():
    assert clean_text("<p>a &amp;   b</p>") == "a & b"


def test_clean_text_handles_nulls():
    assert clean_text(None) == ""


def test_invalid_rows_are_quarantined_with_reason():
    raw = pd.DataFrame(
        [
            {"title": "t1", "content": "<p>a &amp; b</p>", "url": "u1", "published_at": "2026-11-25 20:30:00"},
            {"title": "t1", "content": "<p>a &amp; b</p>", "url": "u1", "published_at": "2026-11-25 20:30:00"},
            {"title": "t2", "content": None, "url": "u2", "published_at": "2026-11-26 10:00:00"},
            {"title": "t3", "content": "c", "url": "u3", "published_at": "not a date"},
        ]
    )
    clean, rejected = clean_news(raw)

    assert list(clean["url"]) == ["u1"]
    assert clean.loc[0, "content"] == "a & b"
    assert dict(zip(rejected["url"], rejected["reject_reason"])) == {
        "u2": "missing_content",
        "u3": "invalid_date",
    }