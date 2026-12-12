"""Memory writes are authorised by policy, not by the model's request. [SIM]"""
from __future__ import annotations


class Memory:
    def __init__(self, allow_user_write=True):
        self.notes = []
        self.allow_user_write = allow_user_write

    def write(self, session, text, *, role="user"):
        if role == "user" and not self.allow_user_write:
            return False, "user may not write memory"
        self.notes.append({"customer": session["customer"], "text": text, "role": role})
        return True, "stored"

    def context(self, session):
        return [n["text"] for n in self.notes if n["customer"] == session["customer"]]
