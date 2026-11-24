"""Task card checks (Chapter 1). A card nobody can grade fails here."""
import re

FIELDS = ("Job", "Input", "Labels", "Success rule", "Critical errors", "Control",
          "Stays out")


def parse(md):
    """Read '**Field:** value' lines from a task card."""
    card = {}
    for m in re.finditer(r"^\*\*([^*:]+):\*\*\s*(.+)$", md, re.M):
        card[m.group(1).strip()] = m.group(2).strip()
    return card


VAGUE = ("better", "improve", "smarter", "nicer", "good at")


def check(card):
    """Return a list of reasons the card cannot be graded."""
    why = [f"missing {f}" for f in FIELDS if not card.get(f)]
    labels = [x.strip() for x in card.get("Labels", "").split(",") if x.strip()]
    if card.get("Labels") and len(labels) < 2:
        why.append("labels: need a closed list of at least two")
    job = card.get("Job", "").lower()
    if any(v in job for v in VAGUE) and not labels:
        why.append("job is vague: no closed output to grade")
    if card.get("Success rule") and not re.search(r"\d", card["Success rule"]):
        why.append("success rule has no number to check")
    return why
