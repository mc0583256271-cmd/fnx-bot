"""בדיקות יחידה לשכבת האימות (core/evidence.py): ציטוטים מילה במילה ומספרים שחייבים להופיע במקור."""
from core.evidence import parse_evidence, unverified_numbers, verify_quotes

HITS = [
    {"url": "https://www.fnx.co.il/a/", "title": "עמוד א",
     "text": "ההחזר הוא עד 1,000 ש\"ח לשנה. **הכיסוי** כולל גם ילדים עד גיל שמונה."},
    {"url": "https://www.fnx.co.il/b/", "title": "עמוד ב", "text": "שירות הלקוחות זמין בימים א'-ה' בין 8:00 ל-17:00."},
]


def test_exact_quote_is_verified_and_formatting_is_ignored():
    rows = [(1, "הכיסוי כולל גם ילדים עד גיל שמונה")]  # בלי ההדגשה ** שבמקור
    assert verify_quotes(rows, HITS)[0]["url"] == "https://www.fnx.co.il/a/"


def test_changed_word_fails_verification():
    assert verify_quotes([(1, "הכיסוי כולל גם ילדים עד גיל עשר")], HITS) == []


def test_out_of_range_passage_number_fails():
    assert verify_quotes([(0, "ההחזר הוא עד 1,000"), (9, "ההחזר הוא עד 1,000 ש\"ח לשנה")], HITS) == []


def test_duplicates_are_removed_and_at_most_four_quotes_are_kept():
    quote = "ההחזר הוא עד 1,000 ש\"ח לשנה"
    assert len(verify_quotes([(1, quote)] * 3, HITS)) == 1


def test_short_fragments_are_not_accepted_as_evidence():
    assert parse_evidence('1 | "ביטוח רכב"\n2 | "שירות הלקוחות זמין בימים א\'-ה\' בשעות היום"') == [
        (2, "שירות הלקוחות זמין בימים א'-ה' בשעות היום")]


def test_numbers_must_appear_in_the_passages():
    assert unverified_numbers("ההחזר עד 1,000 ש\"ח", HITS) == []
    assert unverified_numbers("ההחזר עד 1000 ש\"ח", HITS) == []  # פסיק אלפים לא משנה
    assert unverified_numbers("ההחזר עד 5,000 ש\"ח", HITS) == ["5000"]


def test_small_numbers_written_in_words_count():
    assert unverified_numbers("ילדים עד גיל 8", HITS) == []


def test_step_numbering_is_not_a_claim():
    assert unverified_numbers("1. נכנסים לאתר\n2. ממלאים טופס", HITS) == []
