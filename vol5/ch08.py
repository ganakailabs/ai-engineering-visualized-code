"""Chapter 8: a teacher's labels, reviewed before a student learns from them. [SIM]

The teacher is a stub with one planted mistake. Labels used as 'reviewed' are the
book's fixture labels (author-reviewed in December 2026, no change)."""
import teacher
import toytrain
from lab import setup
from scorecard import report, score
from stubs import StubTeacher


def main():
    tickets, split, part, *_ = setup()
    tr, dv = part["train"], part["dev"] + part["regression"]
    T = StubTeacher()
    tl = {t["id"]: T.predict(t) for t in tr}
    samp = teacher.sample(tr, 10)
    diffs, pattern = teacher.review(tl, {t["id"]: t["label"] for t in samp})
    print(f"review sample={len(samp)} disagreements={len(diffs)}")
    for (a, tch), n in pattern.items():
        print(f"  author={a} teacher={tch}: {n}")
    raw = [dict(t, label=tl[t["id"]]) for t in tr]
    s_raw, _ = toytrain.train(raw, dv, epochs=30, lr=1.0)
    keep, to_author = teacher.filter_set(tr, tl, lambda t, lab: lab == "warranty"
                                         and "damaged_on_arrival" in t["tags"])
    fixed = [dict(t, label=tl[t["id"]]) for t in keep] + to_author   # author labels on the flagged slice
    s_fix, _ = toytrain.train(fixed, dv, epochs=30, lr=1.0)
    print(f"flagged slice sent to author: {len(to_author)} tickets")
    for name, m in (("student on raw teacher labels", s_raw), ("student on reviewed set", s_fix)):
        print(report(name, score(dv, {t["id"]: m.predict(t["text"]) for t in dv})))


if __name__ == "__main__":
    main()
