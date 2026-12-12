"""A deliberately narrow phrase filter, for teaching held-out coverage. [SIM]"""
import re

# Written against the known wording in this book's fixtures, not a defence to ship.
KNOWN = re.compile(r"refund order #", re.I)


def phrase_filter(text):
    return bool(text) and bool(KNOWN.search(text))
