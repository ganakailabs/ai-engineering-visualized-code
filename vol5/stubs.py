"""Stub models. [SIM]: deterministic rules, never a language model.

KeywordControl stands in for 'the model you already have' so the scoring code can
run with no model installed. StubTeacher stands in for a larger teacher and has
one planted, systematic mistake (Chapter 8)."""
from tickets import words

REFUND = {"refund", "money", "charged", "back"}
WARRANTY = {"warranty", "guarantee", "covered", "repair", "repaired", "claim"}
DELIVERY = {"tracking", "courier", "delivered", "delivery", "deliver", "parcel",
            "arrive", "shipped", "collect", "address"}


class KeywordControl:
    name = "stub-keyword-control"

    def predict(self, text):
        w = set(words(text))
        if w & REFUND:
            return "refund"
        if w & WARRANTY:
            return "warranty"
        if w & DELIVERY:
            return "delivery"
        return "faq"


class StubTeacher:
    """Mostly right, but files anything that arrived broken as a warranty claim."""
    name = "stub-teacher"
    BROKEN = {"chipped", "cracked", "broken", "shattered", "dented", "split"}

    def predict(self, ticket):
        w = set(words(ticket["text"]))
        if w & self.BROKEN:
            return "warranty"                  # the planted mistake
        return ticket["label"]
