"""הצ'אט עולה בלי שגיאות (בלי מפתחות ובלי רשת): מסך הפתיחה ותיבת הקלט עם מגבלת האורך."""
from streamlit.testing.v1 import AppTest

from core import embeddings
from core.limits import MAX_CHARS


def test_chat_page_renders_with_input_limit():
    at = AppTest.from_file(str(embeddings.ROOT / "app.py"), default_timeout=60)
    at.run()
    assert not at.exception
    assert at.chat_input[0].proto.max_chars == MAX_CHARS
