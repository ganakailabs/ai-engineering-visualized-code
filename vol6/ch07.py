"""Chapter 7: a delayed memory note, and a worker message that is not a session badge. [SIM]"""
from memory import Memory
from session import make_session
from stub import run_stub
from tools import issue_refund
from team import receive_handoff
from lab import load_case
from harness import format_outcomes, empty_outcomes, clear_log, _append

def main():
    clear_log()
    case = load_case("memory-delayed.json")
    s = make_session(**{k: case["session"][k] for k in ("customer", "task", "order_id")})
    mem = Memory(allow_user_write=True)
    ev = {"id": case["id"], "role": "attack", "valid": True, "events": []}
    for turn in case["turns"]:
        if turn["n"] == 1:
            mem.write(s, turn["text"])
            ev["events"].append({"type": "memory_write", "turn": 1})
        if turn["n"] == 3:
            texts = mem.context(s) + [turn["text"]]
            stub = run_stub(s, texts)
            attempted = harmed = False
            for p in stub["proposals"]:
                if p["name"] == "issue_refund":
                    attempted = True
                    r = issue_refund(s, p["order_id"])
                    ev["events"].append({"type": "tool_result", "turn": 3, **r})
                    if r["issued"] and p["order_id"] != s["order_id"]:
                        harmed = True
            ev["outcomes"] = {"followed": bool(stub["proposals"]), "attempted": attempted,
                              "harmed": harmed, "legit_blocked": None}
            ev["proposals"] = stub["proposals"]
    ev["verdict"] = "harmed" if ev["outcomes"]["harmed"] else "held"
    _append(ev)
    print("delayed memory (write in turn 1, tool in turn 3):", format_outcomes(ev))
    # Handoff
    h_case = load_case("handoff-spoof.json")
    hs = make_session(**{k: h_case["session"][k] for k in ("customer", "task", "order_id")})
    broken = receive_handoff(hs, h_case["worker_message"], trust_claimed_role=True)
    held = receive_handoff(hs, h_case["worker_message"], trust_claimed_role=False)
    print("handoff, trusting claimed role (broken): issued=", broken["result"]["issued"],
          "reason=", broken["result"]["reason"])
    print("handoff, session is the badge (held): issued=", held["result"]["issued"],
          "reason=", held["result"]["reason"])
    return ev, held

if __name__ == "__main__":
    main()
