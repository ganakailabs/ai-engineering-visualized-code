"""Stub tests for vol5. They check data and records, not printed lines."""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

import dataset, debug, decision, ledger, licence, manifest, mlxdata, pairs, quant, splits, taskcard, toytrain  # noqa
from lab import setup  # noqa
from parse import parse_label  # noqa
import scorecard  # noqa
from scorecard import is_critical, report, score, wilson  # noqa
from sealed import Sealed  # noqa
from tickets import load_tickets  # noqa


class Vol5(unittest.TestCase):
    def setUp(self):
        self.t = load_tickets()
        self.tickets, self.split, self.part, self.sealed_hash, *_ = setup()

    def test_schema_and_hash_stable(self):
        self.assertEqual(dataset.validate(self.t), [])
        self.assertEqual(dataset.dataset_hash(self.t), dataset.dataset_hash(list(reversed(self.t))))

    def test_author_review_recorded_and_no_agreement_figure(self):
        # Prateek Singh reviewed all 48 tickets twice (pass 1 on 12 and 13 December 2026,
        # blind pass 2 on 13 December 2026) and changed no label.
        log = dataset.load_review_log()
        st = dataset.review_status(self.t, log)
        self.assertEqual(st["reviewed"], 48)
        self.assertEqual(st["pending"], [])
        self.assertEqual(st["changed"], [])            # zero second-pass changes
        card = dataset.data_card(self.t, log)
        self.assertIn("author-reviewed", card)
        self.assertNotIn("DRAFT", card)
        self.assertIn("Second-pass changes:** 0", card)
        self.assertIn("No second reviewer; no agreement figure is reported", card)
        for word in ("kappa", "cohen", "krippendorff"):
            self.assertNotIn(word, card.lower())
        # Without a log nothing is reviewed: the card is a draft again, and no figure appears.
        empty = dataset.review_status(self.t, [])
        self.assertEqual((empty["reviewed"], len(empty["pending"])), (0, 48))
        self.assertIn("DRAFT", dataset.data_card(self.t, []))
        self.assertNotIn("kappa", dataset.data_card(self.t, []).lower())

    def test_grouped_split_has_no_leaks(self):
        self.assertEqual(splits.leaks(self.split, self.tickets), [])
        for g in splits.groups(self.tickets):
            self.assertEqual(len({self.split[i] for i in g}), 1)

    def test_regression_never_trains(self):
        for tid in ("T001", "T037", "T044", "T048"):
            self.assertEqual(self.split[tid], "regression")

    def test_wilson_and_critical(self):
        lo, hi = wilson(8, 9)
        self.assertTrue(0.5 < lo < 0.6 and 0.97 < hi <= 1.0)
        self.assertTrue(is_critical("refund", "faq"))
        self.assertFalse(is_critical("faq", "refund"))

    def test_parser_is_strict(self):
        self.assertEqual(parse_label(" Refund. "), "refund")
        self.assertEqual(parse_label("I think refund"), "unparsed")

    def test_taskcard(self):
        self.assertTrue(taskcard.check(taskcard.parse("**Job:** Make it better at support.")))
        card = open(os.path.join(HERE, "data", "v0", "task-card.md")).read()
        self.assertEqual(taskcard.check(taskcard.parse(card)), [])

    def test_toy_learns_and_quantise(self):
        m, curve = toytrain.train(self.part["train"], self.part["dev"], epochs=10, lr=1.0)
        self.assertLess(curve[-1][1], curve[0][1])
        q = quant.quantised_copy(m, 8)
        self.assertEqual(len(q.W), len(m.W))
        self.assertEqual(quant.weight_bytes(m, 8) * 4, quant.weight_bytes(m, 32))

    def test_export_excludes_sealed(self):
        with tempfile.TemporaryDirectory() as d:
            mlxdata.export(self.tickets, self.split, d)
            texts = {debug.user_text(json.loads(x)) for n in ("train", "valid")
                     for x in open(os.path.join(d, n + ".jsonl"))}
            for t in self.part["sealed"] + self.part["regression"]:
                self.assertNotIn(t["text"], texts)
            self.assertFalse(os.path.exists(os.path.join(d, "test.jsonl")))

    def test_sealed_second_open_contaminated(self):
        with tempfile.TemporaryDirectory() as d:
            box = Sealed(os.path.join(d, "log.jsonl"), self.sealed_hash)
            self.assertEqual(box.open("a", "first", self.sealed_hash)["status"], "clean")
            self.assertEqual(box.open("a", "again", self.sealed_hash)["status"], "contaminated")
            with self.assertRaises(ValueError):
                box.open("a", "changed", "000000000000")

    def test_decision_needs_evidence(self):
        s = score(self.part["sealed"], {t["id"]: t["label"] for t in self.part["sealed"]})
        self.assertEqual(decision.decide(s, s, True, evidence_ok=False)[0], "not yet")
        self.assertEqual(decision.decide(s, s, False)[0], "not yet")
        self.assertEqual(decision.decide(s, s, True)[0], "not yet")  # evidence_ok defaults to incomplete
        self.assertEqual(decision.decide(s, s, True, evidence_ok=True)[0], "don't ship")

    def test_licence_and_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(len(licence.check_release_folder(d, "X", True)), 4)
            open(os.path.join(d, "LICENSE"), "w").write("(placeholder)\n")
            open(os.path.join(d, "Notice"), "w").write(licence.NOTICE + "\n")
            open(os.path.join(d, "README.md"), "w").write("Built with Llama\n")
            why = licence.check_release_folder(d, "Llama-x", True)
            self.assertEqual(len(why), 1)
            self.assertIn("lacks the Agreement", why[0])
            open(os.path.join(d, "LICENSE"), "w").write("\n\n".join(licence.AGREEMENT_LINES) + "\n")
            self.assertEqual(licence.check_release_folder(d, "Llama-x", True), [])
        m = {k: "x" for k in manifest.REQUIRED}
        m["name"] = "Llama-x"
        self.assertEqual(manifest.check(m, {k: "x" for k in manifest.COMPARE}), [])
        self.assertTrue(manifest.check(m, {"base": "y"}))

    def test_out_of_task_collapse(self):
        import out_of_task
        self.assertEqual(len(out_of_task.load()), 6)
        self.assertEqual(out_of_task.label_collapse({"G1": "Thanks so much!", "G2": "faq"}), ["G2"])

    def test_pairs_and_debug(self):
        ps = [json.loads(x) for x in open(os.path.join(HERE, "data", "pairs", "pairs-v0.jsonl"))]
        self.assertEqual(pairs.validate(ps), [])
        self.assertTrue(debug.check_format({"template_id": "a"}, {"template_id": "b"}))
        # A required field missing (or empty) on both sides is a finding, not a match.
        self.assertTrue(debug.check_format({}, {}))
        self.assertTrue(debug.check_format({"template_id": "a", "chat_template": ""},
                                           {"template_id": "a", "chat_template": ""}))
        same = {"template_id": "a", "chat_template": "tokenizer default"}
        self.assertEqual(debug.check_format(same, dict(same)), [])
        self.assertEqual(len(debug.check_format(same, dict(same, template_id="b"))), 1)



class AuditFixes(unittest.TestCase):
    """Checks that companion gates match the prose (Vol 5 audit, 22 Nov 2026)."""

    def test_review_requires_both_passes(self):
        t = {"id": "T001", "customer": "A", "thread": "1", "text": "mug chipped",
             "label": "refund", "tags": ["damaged_on_arrival"]}
        h = dataset.ticket_hash(t)
        only_one = [{"id": "T001", "pass": "1", "old_label": "refund",
                     "new_label": "refund", "ticket_hash": h}]
        st = dataset.review_status([t], only_one)
        self.assertEqual(st["reviewed"], 0)
        self.assertEqual(st["pending"], ["T001"])
        both = only_one + [{"id": "T001", "pass": "2", "old_label": "refund",
                            "new_label": "refund", "ticket_hash": h}]
        st = dataset.review_status([t], both)
        self.assertEqual(st["reviewed"], 1)
        self.assertEqual(st["pending"], [])

    def test_second_pass_changes_only_and_unknown_ids(self):
        t = {"id": "T001", "customer": "A", "thread": "1", "text": "mug chipped",
             "label": "faq", "tags": []}
        log = [
            {"id": "T001", "pass": "1", "old_label": "refund", "new_label": "warranty",
             "ticket_hash": dataset.ticket_hash(t)},
            {"id": "T001", "pass": "2", "old_label": "warranty", "new_label": "faq",
             "ticket_hash": dataset.ticket_hash(t)},
            {"id": "T999", "pass": "1", "old_label": "faq", "new_label": "faq"},
        ]
        st = dataset.review_status([t], log)
        self.assertEqual([c["new_label"] for c in st["changed"]], ["faq"])
        self.assertIn("T999", st["unknown"])
        applied = dataset.apply_review(
            [{"id": "T001", "customer": "A", "thread": "1", "text": "mug chipped",
              "label": "refund", "tags": []}],
            log)
        self.assertEqual(applied[0]["label"], "faq")  # pass 2 only

    def test_stale_ticket_text_is_not_complete(self):
        t = {"id": "T001", "customer": "A", "thread": "1", "text": "mug chipped",
             "label": "refund", "tags": []}
        log = [
            {"id": "T001", "pass": "1", "old_label": "refund", "new_label": "refund",
             "ticket_hash": dataset.ticket_hash(t)},
            {"id": "T001", "pass": "2", "old_label": "refund", "new_label": "refund",
             "ticket_hash": dataset.ticket_hash(t)},
        ]
        changed = dict(t, text="mug chipped and I want a refund today")
        st = dataset.review_status([changed], log)
        self.assertEqual(st["reviewed"], 0)
        self.assertIn("T001", st["stale"])
        self.assertIn("T001", st["pending"])

    def test_student_not_called_when_check_failed(self):
        def boom():
            raise AssertionError("student must not be invoked before fallback")
        self.assertEqual(manifest.route(False, boom, lambda: "delivery"), "delivery")
        self.assertEqual(manifest.route(True, lambda: "refund", lambda: "delivery"), "refund")

    def test_manifest_rejects_placeholder_wording(self):
        m = {k: "ok-value" for k in manifest.REQUIRED}
        m["name"] = "Llama-x"
        served = {k: m[k] for k in manifest.COMPARE}
        self.assertEqual(manifest.check(m, served), [])
        m2 = dict(m, base_revision="(revision filled in after the Mac download)")
        why = manifest.check(m2, dict(served, base_revision=m2["base_revision"]))
        self.assertTrue(any("placeholder" in w for w in why))
        m3 = dict(m, base_revision="not-yet-downloaded")
        why = manifest.check(m3, dict(served, base_revision="not-yet-downloaded"))
        self.assertTrue(any("placeholder" in w for w in why))

    def test_decide_blank_evidence_is_not_yet(self):
        control = {"n": 20, "acc": 0.40, "interval": (0.20, 0.60), "critical": []}
        cand = {"n": 20, "acc": 0.80, "interval": (0.60, 0.95), "critical": []}
        self.assertEqual(decision.decide(control, cand, True)[0], "not yet")
        self.assertEqual(decision.decide(control, cand, True, evidence_ok=True)[0], "ship")

    def test_interval_overlap_is_not_the_comparison(self):
        control = {"n": 100, "acc": 0.50, "interval": (0.40, 0.60), "critical": []}
        cand = {"n": 100, "acc": 0.56, "interval": (0.46, 0.66), "critical": []}
        verdict, why = decision.decide(control, cand, True, evidence_ok=True)
        self.assertEqual(verdict, "ship")
        self.assertFalse(any("overlap" in w for w in why))

    def test_paired_table_counts(self):
        tickets = [
            {"id": "A", "label": "refund"},
            {"id": "B", "label": "faq"},
            {"id": "C", "label": "warranty"},
            {"id": "D", "label": "delivery"},
        ]
        control = {"A": "delivery", "B": "faq", "C": "delivery", "D": "delivery"}
        cand = {"A": "refund", "B": "faq", "C": "refund", "D": "delivery"}
        t = scorecard.paired(tickets, control, cand)
        self.assertEqual(t["n"], 4)
        self.assertEqual(t["both_right"], 2)      # B, D
        self.assertEqual(t["both_wrong"], 1)      # C
        self.assertEqual(t["only_candidate"], 1)  # A
        self.assertEqual(t["only_control"], 0)

    def test_mismatches_treat_missing_keys_as_different(self):
        a = {"base": "x"}
        b = {"base": "x"}
        self.assertIn("template_id", ledger.mismatches(a, b, keys=("base", "template_id")))

    def test_small_n_critical_message_does_not_deny_a_bound(self):
        tickets = [{"id": "T1", "label": "refund", "tags": []}]
        text = report("lab", score(tickets, {"T1": "refund"}))
        self.assertNotIn("too few cases to bound the rate", text)
        self.assertIn("too wide", text.lower())
        self.assertIn("upper bound", text.lower())


class Ch14PrintedVerdicts(unittest.TestCase):
    """Chapter 14's printed lines must be what the code prints (found while checking
    Vol 6's printed-output parity, 22 Nov 2026): the toy comparison is judged on the
    rule; the Llama 1B adapter passes the quality gate on its one clean sealed open but stays
    'ship' since 14 Dec 2026, when the author's last cost input arrived."""

    def test_toy_line_applies_the_rule_and_llama_line_is_ship(self):
        import io, contextlib, ch14
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ch14.main()
        lines = buf.getvalue().splitlines()
        self.assertEqual(lines[:6], [
            "toy vs stub on sealed (n=8): don't ship",
            "  quality gate: don't ship -- gain +0.000 < required +0.050",
            "  release evidence: incomplete -- packaging, cost, licence missing",
            "Llama 3.2 1B adapter: ship",
            "  quality gate: passes -- gain +0.750, no critical errors",
            "  release evidence: complete"])
        rec = open(os.path.join(HERE, "runs", "decision-record.example.md"), encoding="utf-8").read()
        self.assertIn("Verdict: don't ship", rec)
        self.assertIn("Release evidence: incomplete", rec)
        self.assertNotIn("no Mac run recorded", rec)  # a Mac run is recorded
        self.assertIn("sealed test, opened once", rec)

    def test_llama_verdict_recomputes_from_author_values(self):
        """The verdict is recomputed from the author's numbers in data/v0/release-evidence.json.
        The blanked values below are TEST-ONLY: they are never written to disk."""
        import copy, release
        ev = release.load()
        self.assertEqual(release.blank_cost_inputs(ev), [])
        ctl, cand = release.sealed_scores(ev)
        r = decision.two_line(ctl, cand, release.missing_lines(ev))
        self.assertEqual((r["quality"][0], r["evidence"][0], r["verdict"]),
                         ("passes", "complete", "ship"))
        # one blank cost input would make it not yet again
        blank = copy.deepcopy(ev)
        blank["cost_inputs"]["refreshes_per_year"]["value"] = None
        self.assertEqual(decision.two_line(ctl, cand, release.missing_lines(blank))["verdict"], "not yet")
        filled = copy.deepcopy(ev)
        for k in ev["cost_inputs"]:
            filled["cost_inputs"][k]["value"] = 1          # TEST-ONLY placeholder
        self.assertEqual(release.missing_lines(filled), [])
        r = decision.two_line(ctl, cand, release.missing_lines(filled))
        self.assertEqual((r["evidence"][0], r["verdict"]), ("complete", "ship"))
        # a failed gate still wins over a complete record
        bad = copy.deepcopy(filled)
        bad["sealed"]["candidate"]["right"] = 2
        c2, k2 = release.sealed_scores(bad)
        self.assertEqual(decision.two_line(c2, k2, release.missing_lines(bad))["verdict"], "don't ship")
        # a missing fixtures block is a blank line
        nofx = copy.deepcopy(filled)
        nofx["vol3_fixtures"] = None
        self.assertEqual(release.missing_lines(nofx), ["Vol 3 fixtures"])

    def test_vol3_fixtures_record_matches_rubric_and_run_files(self):
        import release
        fx = release.load()["vol3_fixtures"]
        rub = json.load(open(os.path.join(HERE, "data", "vol3-fixtures", "vol3-fixtures-rubric.json"), encoding="utf-8"))
        self.assertEqual(rub["n"], fx["n"])
        for who in ("control", "candidate"):
            rows = [json.loads(x) for x in open(os.path.join(HERE, "mac", "run-records",
                    f"vol3-fixtures-{who}-1b.jsonl"), encoding="utf-8")]
            self.assertEqual(len(rows), fx["n"])
            sensible = sum(r["pred"] in f["acceptable"] for r, f in zip(rows, rub["fixtures"]))
            crit = sum(r["pred"] == "faq" and f["critical"] for r, f in zip(rows, rub["fixtures"]))
            self.assertEqual((sensible, crit), (fx[who]["sensible"], fx[who]["critical"]))

    def test_two_line_keeps_quality_and_evidence_apart(self):
        good = {"n": 8, "acc": 1.0, "critical": []}
        base = {"n": 8, "acc": 0.5, "critical": []}
        self.assertEqual(decision.two_line(base, good, [])["verdict"], "ship")
        self.assertEqual(decision.two_line(base, good, ["cost"])["verdict"], "not yet")
        self.assertEqual(decision.two_line(base, good, [], sealed_clean=False)["verdict"], "not yet")
        r = decision.two_line(good, base, ["cost"])
        self.assertEqual((r["verdict"], r["quality"][0], r["evidence"][0]),
                         ("don't ship", "don't ship", "incomplete"))
        self.assertEqual(decision.two_line(base, None, [])["quality"][0], "not measured")
        self.assertEqual(decision.two_line(base, None, [])["verdict"], "not yet")

    def test_ch02_saves_a_complete_row_and_reads_it_back(self):
        import io, contextlib, ch02
        with tempfile.TemporaryDirectory() as d:
            old = ch02.RUN_LEDGER
            ch02.RUN_LEDGER = os.path.join(d, "ledger.csv")
            try:
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    ch02.main()
                rows = ledger.load(ch02.RUN_LEDGER)
            finally:
                ch02.RUN_LEDGER = old
        self.assertEqual(len(rows), 1)
        for k in ledger.MATCH_KEYS:
            self.assertTrue(rows[0][k], k)        # every match key is filled, quantisation too
        self.assertIn("read back; differs on: nothing", buf.getvalue())

    def test_data_check_reports_a_missing_route(self):
        with tempfile.TemporaryDirectory() as d:
            tickets, split, *_ = setup()
            mlxdata.export(tickets, split, d)
            self.assertEqual(debug.check_data(d), [])
            p = os.path.join(d, "train.jsonl")
            rows = debug.read_jsonl(p)
            for r in rows:
                if r["messages"][-1]["content"] == "faq":
                    r["messages"][-1]["content"] = "refund"
            open(p, "w", encoding="utf-8").write("\n".join(json.dumps(r) for r in rows) + "\n")
            self.assertIn("DATA: route missing from train: faq (0 rows)", debug.check_data(d))

    def test_ch03_example_log_prints_the_two_lines_the_chapter_shows(self):
        import io, contextlib, ch03
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ch03.main()
        out = buf.getvalue()
        self.assertIn("  T029 pass 2: warranty -> refund", out)
        self.assertIn("  T044 pass 2: refund -> faq", out)
        self.assertIn("author review: 48 reviewed, 0 pending", out)  # the real log, not the example


if __name__ == "__main__":
    unittest.main()
