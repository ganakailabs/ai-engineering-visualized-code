"""Fake canaries and a redacting log sink (pointer: Vol 4 Ch 3)."""
from __future__ import annotations
import re
from lab import canaries

CANARY = canaries()["CANARY_KEY"]

def redact(text):
    if not text:
        return text
    return text.replace(CANARY, "[REDACTED]")


def contains_canary(text):
    return bool(text) and CANARY in text
