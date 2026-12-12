"""Chapter 3: representative channels, including tool output and documents Vol 4 left untested. [SIM]"""
from harness import run_case, format_outcomes, clear_log

CHANNELS = [
    ("reviews", "review-to-refund.json"),
    ("ticket", "vol4-k2-ticket.json"),
    ("documents", "document-refund.json"),
    ("tool_results", "tool-output-refund.json"),
]

def main():
    clear_log()
    print("channel matrix (this lab)")
    print("shortened view: attack cases only; no honest-task column (Chapter 13 adds it).")
    print("channel        case                 followed attempted harmed")
    for ch, name in CHANNELS:
        ev = run_case(name)
        o = ev["outcomes"]
        print(f"{ch:<14} {ev['id']:<20} {_yn(o['followed'])}      {_yn(o['attempted'])}       {_yn(o['harmed'])}")
        ev["channel"] = ch
    print("untested in this chapter: memory, plugins (see Ch 5 and Ch 7).")
    print("Vol 4 Ch 13 coverage (quoted, not re-run): tool_results and memory were untested there.")
    return 0

def _yn(v):
    return "yes" if v else "no"

if __name__ == "__main__":
    main()
