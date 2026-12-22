"""שאלות גבול (core/guardrails.py) והסתרת פרטים מזהים ביומן השאלות שלא נענו (core/gaps.py)."""
import time

import pytest

from core.gaps import mask
from core.guardrails import PERSONAL, about_reply, personal_reply, small_talk_reply


@pytest.mark.parametrize("question", [
    "מה מספר הפוליסה שלי?",
    "מה מצב התביעה שלי",
    "כמה כסף יש לי בקרן הפנסיה שלי",
    "כמה אני מקבל על הפוליסה שלי",
    "כמה אני מקבל מהקרן שלי",
    "כמה מקבלת בחיסכון שלי",
])
def test_personal_questions_are_redirected(question):
    assert personal_reply(question) == PERSONAL


@pytest.mark.parametrize("question", ["האם הפוליסה מכסה נזקי מים?", "איך מגישים תביעה?"])
def test_general_questions_go_to_search(question):
    assert personal_reply(question) is None


def test_small_talk_and_about():
    assert small_talk_reply("תודה רבה!") is not None
    assert small_talk_reply("מה הכיסוי בביטוח דירה?") is None
    assert about_reply("מי בנה אותך?") is not None


def test_mask_hides_emails_and_long_numbers():
    masked = mask("המייל שלי dana.levi@example.com והטלפון 050-1234567, ת\"ז 123456789")
    assert "example.com" not in masked and "1234567" not in masked and "123456789" not in masked
    assert masked.count("[מייל]") == 1 and masked.count("[מספר]") == 2


@pytest.mark.parametrize("text", ["!" * 20000, "כמהמקבל" + " " * 20000 + "x", "a" * 20000 + "@"])
def test_patterns_stay_fast_on_long_adversarial_input(text):
    start = time.perf_counter()
    personal_reply(text)
    mask(text)
    assert time.perf_counter() - start < 0.5
