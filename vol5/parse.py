"""Turn raw model text into one label. Strict on purpose (Chapters 2, 6, 7)."""
from tickets import ROUTES


def parse_label(text):
    """Exactly one route word, alone, after trimming spaces, quotes and a full stop."""
    t = text.strip().strip("\"'`").strip().rstrip(".").strip().lower()
    return t if t in ROUTES else "unparsed"
