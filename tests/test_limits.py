"""מגבלות הקלט: אורך שאלה וקצב שאלות לכל חלון דפדפן (core/limits.py)."""
from core.limits import MAX_CHARS, RATE_PER_HOUR, RATE_PER_MINUTE, check_rate, clean_question


def test_long_question_is_truncated():
    assert len(clean_question("א" * (MAX_CHARS * 3))) == MAX_CHARS


def test_whitespace_and_empty_input():
    assert clean_question("  שאלה  \n") == "שאלה"
    assert clean_question(None) == ""


def _ask(times, stamps=None):
    stamps, results = list(stamps or []), []
    for now in times:
        blocked, stamps = check_rate(stamps, now)
        results.append(blocked)
    return results, stamps


def test_per_minute_limit():
    results, _ = _ask([1000 + i for i in range(RATE_PER_MINUTE + 1)])
    assert results == [False] * RATE_PER_MINUTE + [True]


def test_limit_resets_after_a_minute():
    results, stamps = _ask([1000 + i for i in range(RATE_PER_MINUTE)])
    blocked, _ = check_rate(stamps, 1000 + 61 + RATE_PER_MINUTE)
    assert blocked is False


def test_blocked_questions_are_not_counted():
    _, stamps = _ask([1000 + i for i in range(RATE_PER_MINUTE)])
    for _ in range(20):
        blocked, stamps = check_rate(stamps, 1010)
        assert blocked
    assert len(stamps) == RATE_PER_MINUTE


def test_per_hour_limit():
    # שאלה כל 15 שניות: מתחת למגבלת הדקה, אבל אחרי RATE_PER_HOUR שאלות בשעה - חסום.
    results, _ = _ask([i * 15 for i in range(RATE_PER_HOUR + 1)])
    assert results[:RATE_PER_HOUR] == [False] * RATE_PER_HOUR
    assert results[RATE_PER_HOUR] is True


def test_old_questions_expire_after_an_hour():
    _, stamps = _ask([i * 15 for i in range(RATE_PER_HOUR)])
    blocked, stamps = check_rate(stamps, RATE_PER_HOUR * 15 + 3600)
    assert blocked is False
    assert len(stamps) < RATE_PER_HOUR
