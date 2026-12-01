import pytest

from road_safety.config import GAZETTEER_PATH
from road_safety.extraction import EventExtractor, Extraction
from road_safety.text import normalize_arabic


@pytest.fixture(scope="module")
def extractor() -> EventExtractor:
    return EventExtractor.from_yaml(GAZETTEER_PATH)


def test_normalize_unifies_hamza_and_ta_marbuta():
    assert normalize_arabic("الإقليمية") == "الاقليميه"


def test_full_sentence(extractor):
    result = extractor.extract("تصادم سيارتين على الطريق الدائري عند الوراق مساء الأربعاء")
    assert result.accident_types == ("collision",)
    assert result.roads == ("Ring Road",)
    assert result.areas == ("Warraq",)
    assert result.times_of_day == ("evening",)


def test_hamza_variants_still_match(extractor):
    assert extractor.extract("الطريق الإقليمي").roads == ("Regional Ring Road",)


def test_arabic_prefixes_are_handled(extractor):
    assert extractor.extract("انقلاب سيارة بالمنيب").areas == ("Moneeb",)
    assert extractor.extract("حريق مخزن للوراق").areas == ("Warraq",)


def test_no_match_inside_longer_word(extractor):
    assert extractor.extract("مجيزه").areas == ()


def test_multiple_areas_ordered_by_appearance(extractor):
    assert extractor.extract("من المنيب إلى الوراق").areas == ("Moneeb", "Warraq")


def test_unrelated_text_returns_empty(extractor):
    assert extractor.extract("خبر عن الطقس") == Extraction()