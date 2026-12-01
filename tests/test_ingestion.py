import pytest
from xml.etree.ElementTree import ParseError

from road_safety.ingestion import parse_rss

SAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>t</title>
<item>
  <title>تصادم على الدائري</title>
  <link>https://example.com/1</link>
  <pubDate>Wed, 25 Nov 2026 18:30:00 GMT</pubDate>
  <description>&lt;p&gt;نص&lt;/p&gt;</description>
</item>
<item><title>بدون تاريخ</title><link>https://example.com/2</link></item>
</channel></rss>""".encode("utf-8")


def test_parse_rss_extracts_fields():
    first = parse_rss(SAMPLE, source="demo")[0]
    assert first["title"] == "تصادم على الدائري"
    assert first["url"] == "https://example.com/1"
    assert first["published_at"] == "2026-11-25T18:30:00+00:00"
    assert first["content"] == "<p>نص</p>"
    assert first["source"] == "demo"


def test_missing_fields_become_none():
    second = parse_rss(SAMPLE, source="demo")[1]
    assert second["published_at"] is None
    assert second["content"] is None


def test_malformed_xml_raises():
    with pytest.raises(ParseError):
        parse_rss(b"<rss>", source="demo")