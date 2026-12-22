"""Checks on sheet generation, sealing and scoring."""
import csv
import tempfile
import unittest
from pathlib import Path

import numpy as np

import make_targets as mk
import matcher
import score


class Experiment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        cls.digest = mk.main("test seed", cls.dir/"sheets", cls.dir/"key", 30)
        cls.key = score.load(cls.dir/"key"/"answers.csv")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def answer(self, rule):
        rows = []
        for r in self.key:
            status, text = rule(r)
            rows.append(dict(sheet=r["sheet"], line=r["line"], status=status, answer=text))
        return score.join(self.key, rows)

    def result(self, rows):
        return {name: (k, n) for name, k, n, *_ in score.report(rows)}

    def test_design_matches_the_protocol(self):
        count = {k: sum(r["kind"] == k for r in self.key) for k in score.KINDS}
        self.assertEqual(count, dict(major=30, wreck=30, listed=120, unlisted=90, blank=30, shuffled=60))
        self.assertEqual({r["face"] for r in self.key}, {"5", "6"})
        self.assertEqual({int(r["line"]) for r in self.key}, set(range(2, 14)))

    def test_lists_do_not_overlap_and_fit_the_samples(self):
        a, b = mk.words("listed.txt"), mk.words("unlisted.txt")
        self.assertEqual((len(a), len(set(a)), len(b), len(set(b))), (120, 120, 60, 60))
        self.assertFalse(set(a) & set(b))
        self.assertTrue({"MAJOR", "WRECK"} <= set(a))
        self.assertTrue(all(len(w) == 5 and not set(w) & set("QXZ") for w in a + b))

    def test_shuffled_targets_are_not_words(self):
        known = set(mk.words("listed.txt")) | set(mk.words("unlisted.txt"))
        self.assertFalse({r["answer"] for r in self.key if r["kind"] == "shuffled"} & known)

    def test_same_seed_same_key_and_other_seed_other_key(self):
        same = mk.main("test seed", self.dir/"s2", self.dir/"k2", 30)
        other = mk.main("another", self.dir/"s3", self.dir/"k3", 30)
        self.assertEqual(self.digest, same)
        self.assertNotEqual(self.digest, other)

    def test_sheet_names_do_not_reveal_the_source(self):
        faces = {r["sheet"]: r["face"] for r in self.key}
        ordered = [faces[s] for s in sorted(faces)]
        self.assertNotEqual(ordered, ["5", "6"] * 15)
        self.assertNotEqual(ordered, sorted(ordered))

    def test_perfect_reader(self):
        r = self.result(self.answer(lambda r: ("read", r["answer"]) if r["answer"] else ("blank", "")))
        self.assertEqual(r["exact, all words"], (270, 270))
        self.assertEqual(r["false MAJOR, target is something else"], (0, 330))
        self.assertEqual(r["letters reported on a blank"], (0, 30))

    def test_reader_who_always_says_major(self):
        r = self.result(self.answer(lambda r: ("read", "MAJOR")))
        self.assertEqual(r["exact, major"], (30, 30))
        self.assertEqual(r["false MAJOR, target is something else"], (330, 330))
        self.assertEqual(r["exact, wreck"], (0, 30))

    def test_abstaining_counts_against_recovery(self):
        r = self.result(self.answer(lambda r: ("abstain", "")))
        self.assertEqual(r["exact, all words"], (0, 270))
        self.assertEqual(r["abstained on a word"], (270, 270))
        self.assertEqual(r["exact among answered words"], (0, 0))

    def test_bad_answer_files_are_rejected(self):
        good = [dict(sheet=r["sheet"], line=r["line"], status="abstain", answer="") for r in self.key]
        for bad in (good[1:], good + good[:1], [dict(good[0], status="guess")] + good[1:],
                    [dict(good[0], answer="MAJOR")] + good[1:]):
            with self.assertRaises(ValueError):
                score.join(self.key, bad)

    def test_templates_never_come_from_the_sheet_itself(self):
        ink, page, letter, _ = matcher.samples()
        a, b = matcher.templates_for(5), matcher.templates_for(6)
        self.assertEqual(a.shape, (3, 23, 13*15))
        self.assertFalse(np.allclose(a, b))
        j = ink[(page == 6) & (letter == "J")].mean(0)
        expected = matcher.unit(matcher.project(j[None], matcher.SETTINGS[0]).reshape(1, -1))[0]
        np.testing.assert_allclose(a[0, matcher.LETTERS.index("J")], expected)

    def test_answer_rule(self):
        s = np.zeros((5, 23))
        for i, c in enumerate("MAJOR"):
            s[i, matcher.LETTERS.index(c)] = 1
        self.assertEqual(matcher.answer(s, 5, True, .1)[:2], ("read", "MAJOR"))
        self.assertEqual(matcher.answer(s, 5, True, 2)[0], "abstain")
        self.assertEqual(matcher.answer(s, 1, True, .1)[0], "blank")
        self.assertEqual(matcher.answer(s, 5, False, .1)[0], "missed")
        self.assertEqual(matcher.answer(np.zeros((5, 23)), 5, True, 0)[0], "abstain")

    def test_calibration_keeps_errors_under_the_limit(self):
        self.assertEqual(matcher.calibrate([1, 2, 3, 4], [False, True, True, True]), 2)
        self.assertIsNone(matcher.calibrate([1, 2], [False, False]))

    def test_zero_events_still_get_an_upper_limit(self):
        rows = self.answer(lambda r: ("abstain", ""))
        k, n, rate, lo, hi = score.by_sheet(rows, lambda r: r[2] != "MAJOR", lambda r: r[4] == "MAJOR")
        self.assertEqual((k, n, rate, lo), (0, 330, 0, 0))
        self.assertAlmostEqual(hi, 1 - .025 ** (1/30))


if __name__ == "__main__":
    unittest.main()
