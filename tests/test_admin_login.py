"""עמוד המנהל: סגור בלי סיסמה, סיסמה שגויה לא נכנסת, ואחרי 5 ניסיונות שגויים - נעילה."""
import pytest
from streamlit.testing.v1 import AppTest

from core import embeddings

APP = str(embeddings.ROOT / "app.py")
LOCKED = "יותר מדי ניסיונות שגויים"


@pytest.fixture
def isolated_keys(monkeypatch, tmp_path):
    # בלי הקובץ .env המקומי ובלי Secrets: רק מה שהבדיקה מגדירה.
    monkeypatch.setattr(embeddings, "ENV_FILE", tmp_path / ".env")
    monkeypatch.setattr(embeddings, "_streamlit_secret", lambda name: "")
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)


def _page():
    at = AppTest.from_file(APP, default_timeout=60)
    at.switch_page("views/admin.py")  # כמו כניסה לכתובת /admin
    at.run()
    return at


def _texts(at):
    return " ".join(str(e.value) for e in list(at.error) + list(at.warning) + list(at.markdown))


def test_admin_page_is_closed_without_a_password(isolated_keys):
    at = _page()
    assert "עמוד הניהול סגור" in _texts(at)
    assert len(at.text_input) == 0


def test_wrong_password_does_not_log_in_and_locks_after_five_tries(isolated_keys, monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "correct-horse-battery-staple")
    at = _page()
    for _ in range(5):
        at.text_input[0].input("wrong-password")
        at.button[0].click()
        at.run()
        assert not ("admin" in at.session_state and at.session_state["admin"])
    at.run()
    assert LOCKED in _texts(at)
    # גם הסיסמה הנכונה לא עוזרת בזמן הנעילה: טופס הכניסה לא מוצג בכלל.
    assert len(at.text_input) == 0


def test_correct_password_logs_in(isolated_keys, monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "correct-horse-battery-staple")
    at = _page()
    at.text_input[0].input("correct-horse-battery-staple")
    at.button[0].click()
    at.run()
    assert at.session_state["admin"] is True
