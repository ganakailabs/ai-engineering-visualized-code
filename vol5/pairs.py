"""Preference pairs: schema, split, and an abstain-everything check (Chapter 9).

Pair schema follows the common prompt / chosen / rejected shape (TRL DPO docs)."""
import hashlib

ABSTAIN = "I can't confirm that from our records"


def validate(pairs):
    bad = []
    for i, p in enumerate(pairs):
        for k in ("prompt", "chosen", "rejected", "answerable"):
            if k not in p:
                bad.append(f"pair {i}: missing {k}")
        if p.get("chosen") == p.get("rejected"):
            bad.append(f"pair {i}: chosen == rejected")
    return bad


def split_pairs(pairs, salt="pairs-v0", held_out=0.3):
    key = lambda p: int(hashlib.sha256((salt + p["prompt"]).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
    train = [p for p in pairs if key(p) >= held_out]
    test = [p for p in pairs if key(p) < held_out]
    return train, test


def abstain_report(replies, pairs):
    """replies: {prompt: reply}. Abstaining on an unanswerable prompt is right;
    abstaining on an answerable one is the over-correction to watch for."""
    ans = [p for p in pairs if p["answerable"]]
    una = [p for p in pairs if not p["answerable"]]
    a_abst = sum(replies[p["prompt"]].startswith(ABSTAIN) for p in ans)
    u_abst = sum(replies[p["prompt"]].startswith(ABSTAIN) for p in una)
    return {"answerable": len(ans), "abstained_on_answerable": a_abst,
            "unanswerable": len(una), "abstained_on_unanswerable": u_abst}
