"""
מגבלות קלט לצ'אט - מוגנות בבדיקות (tests/test_limits.py).

- אורך: שאלה ארוכה מ-MAX_CHARS נחתכת (גם תיבת הקלט מגבילה, אבל שאלה יכולה להגיע גם מכפתור או מחזרה על שאלה).
- קצב: עד RATE_PER_MINUTE שאלות בדקה ו-RATE_PER_HOUR בשעה לכל חלון דפדפן (session) - הגנה על מכסת המודל.
"""
MAX_CHARS = 500           # שאלה ארוכה מזה נחתכת בתיבת הקלט
RATE_PER_MINUTE = 6       # הגנה על מכסת המודל: שאלות לדקה לכל חלון דפדפן
RATE_PER_HOUR = 60


def clean_question(text):
    """רווחים מיותרים בקצוות נמחקים, והשאלה נחתכת ל-MAX_CHARS תווים."""
    return (text or "").strip()[:MAX_CHARS]


def check_rate(stamps, now):
    """(האם חסום, זמני השאלות המעודכנים). stamps = זמני השאלות הקודמות בחלון הזה.
    שאלה שנחסמה לא נספרת, כך שאחרי דקה אפשר לשאול שוב."""
    recent = [t for t in stamps if now - t < 3600]
    if sum(now - t < 60 for t in recent) >= RATE_PER_MINUTE or len(recent) >= RATE_PER_HOUR:
        return True, recent
    return False, recent + [now]
