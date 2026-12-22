"""Checks of the experiment design and agreement between the paper and tables."""
import csv
import json
import unittest

import numpy as np

import measure
import sensitivity
import shapes
from period import labels, samples


class Checks(unittest.TestCase):
    def test_distinct_sources_and_sizes(self):
        ink, page, letters, group = samples()
        self.assertEqual(set(page), {5, 6})
        for number, count in [(5, 177), (6, 201)]:
            selected = (page == number)
            self.assertEqual(selected.sum(), count)
            self.assertEqual(len(set(group[selected])), 25)
            self.assertEqual((letters[selected] == "J").sum(), 1)
        self.assertTrue(set(letters[page == 5]) <= set(letters[page == 6]))
        self.assertTrue((ink.sum((1, 2)) > 0).all())

    def test_alternate_samples_and_reference_substitution(self):
        ink, page, letters, group = samples("29")
        self.assertEqual(ink.shape, (163, 23, 19))
        self.assertEqual(set(page), {29})
        self.assertEqual(len(set(group)), 25)
        self.assertEqual(set(letters), set(sensitivity.SHARED))
        self.assertEqual([(letters == c).sum() for c in "JK"], [1, 2])
        base = shapes.templates()
        for swap in ("J", "K", "JK", sensitivity.SHARED):
            other = shapes.templates(swap)
            changed = np.any(other != base, axis=(0, 2))
            self.assertEqual(set(np.array(list(shapes.LETTERS))[changed]), set(swap))

    def test_page_52_replaces_only_letters_it_contains(self):
        ink, page, letters, _ = samples("52")
        self.assertEqual(ink.shape, (87, 23, 19))
        self.assertEqual(set(page), {52})
        self.assertEqual(set(letters), set(sensitivity.PAGE52))
        self.assertEqual([(letters == c).sum() for c in "CJKMV"], [4, 0, 2, 3, 1])
        changed = np.any(shapes.templates(sensitivity.PAGE52, "52") != shapes.templates(), axis=(0, 2))
        self.assertEqual(set(np.array(list(shapes.LETTERS))[changed]), set(sensitivity.PAGE52))

    def test_labels_follow_the_page_and_not_the_dictionary(self):
        # The operator typed CONCIEVABLY. The first label file corrected the spelling,
        # which swapped one E sample with one I sample.
        _, _, letters, group = samples("29")
        self.assertEqual("".join(letters[group == 22]), "CONCIEVABLY")
        with (measure.HERE/"label-review.csv").open(encoding="ascii") as f:
            review = list(csv.DictReader(f))
        self.assertEqual(len(review), 541)
        self.assertEqual(sum(r["first_label"] != r["second_reading"] for r in review), 7)
        self.assertEqual(sum(r["first_label"] != r["final_label"] for r in review), 2)
        final = {(r["page"], r["x"], r["y"]): r["final_label"] for r in review}
        for suffix in ("", "29"):
            for r in labels(suffix):
                self.assertEqual(final[r["page"], r["x"], r["y"]], r["label"])

    def test_blur_does_not_cross_word_boundaries(self):
        tiles = samples("29")[0][:3]
        isolated = shapes.simulated(tiles, 10, 0, 0, 4)
        together = shapes.simulated(tiles, 10, 0, 0, 4, np.array([1, 1, 2]))
        np.testing.assert_array_equal(isolated[:, 2], together[:, 2])
        self.assertTrue((together[:, :2] > isolated[:, :2]).any())

    def test_matcher_cannot_use_neighbors(self):
        ink, page, _, _ = samples()
        patches = shapes.simulated(ink[page == 5][:20], 7.5, 4, .1, 1)
        models = shapes.templates()
        scores = shapes.correlate(patches, models)
        perm = np.random.default_rng(2).permutation(20)
        shuffled = shapes.correlate(patches[:, perm], models)
        np.testing.assert_allclose(shuffled, scores[:, perm], atol=1e-12)
        alone = shapes.correlate(patches[:, :1], models)
        np.testing.assert_allclose(alone, scores[:, :1], atol=1e-12)

    def test_outside_grid_ignores_local_contrast_given_trace(self):
        with np.load(measure.ROOT/"row-inputs.npz", allow_pickle=False) as f:
            for img in f["luminance"].astype(float):
                profile = measure.geo.prof(img, measure.geo.trace(img))
                edited = profile.copy()
                # Include the two edges missed by the initial test. This used
                # to move pitch in A because the smoothing window crossed them.
                edited[1660-760:2291-760] = 0
                def outside(p):
                    grid = measure.outside_grid(p)
                    _, rows = measure.spacing(p, "outside", grid)
                    return grid, [row[2] for row in rows]
                x, thresholds = outside(profile)
                other, other_thresholds = outside(edited)
                np.testing.assert_allclose(x, other, atol=1e-8, rtol=0)
                self.assertEqual(thresholds, other_thresholds)

    def test_no_hidden_pixels_can_move_full_fit(self):
        with np.load(measure.ROOT/"row-inputs.npz", allow_pickle=False) as f:
            for img in f["luminance"].astype(float):
                for bounds in ((1750, 2200), measure.OUTSIDE):
                    left, right = bounds
                    hidden = img.copy()
                    hidden[:, left-760:right-759] = np.nan
                    original = list(measure.hidden_fits(img, bounds))
                    changed = list(measure.hidden_fits(hidden, bounds))
                    self.assertEqual(len(changed), 2)
                    for a, b in zip(original, changed):
                        self.assertEqual(a[0], b[0])
                        for x, y in zip(a[1:], b[1:]):
                            self.assertTrue(np.isfinite(y).all())
                            np.testing.assert_array_equal(x, y)

    def test_common_pool_includes_missing_targets_and_excludes_unseen_letters(self):
        pool = sensitivity.candidates(["MAJOR", "STORY", "QUEEN", "FROZE", "NO"],
                                      ("MAJOR", "WRECK"))
        self.assertEqual(pool, ["MAJOR", "STORY", "WRECK"])

    def test_tied_first_is_not_a_win_and_pooled_rank_is_separate(self):
        # Two individual winners can still tie on their average.
        a = np.zeros((49, 25))
        b = np.zeros_like(a)
        a[23, ord("M")-65] = 1
        b[23, ord("W")-65] = 1
        studies = {("test", "raw"): [("A", a), ("B", b)]}
        rows = list(sensitivity.ranks([], studies))
        result = next(r for r in rows if r[:2] == ["test", "raw"] and r[3] == "MAJOR")
        self.assertEqual(result[4:], [2, 1, 1, "TIE", 0, 2, 1, 1, 2])

    def test_grid_alignment(self):
        original = json.loads((measure.ROOT/"shape-inputs.json").read_text())
        for _, _, name, _, x, rows in measure.frames():
            self.assertTrue((np.diff(x) > 0).all())
            for slot, cell in [(9, 13), (24, 28), (30, 34)]:
                self.assertLess(abs(x[slot-1] - original["X"][0][cell] - 730), 10)
            if name != "hand":
                self.assertEqual(len(rows), 15)
                self.assertEqual(next(r[3] for r in rows if r[:2] == [0, 1]), "-XXXXX-XXX-")


class PhotoIndex(unittest.TestCase):
    def test_counts_in_the_audit(self):
        with (measure.HERE/"photo-index.csv").open(encoding="ascii") as f:
            rows = list(csv.DictReader(f))
        cards = [r for r in rows if r["card_frame"] != "none"]
        self.assertEqual((len(cards), len({r["case"] for r in cards})), (110, 102))
        self.assertEqual(len({r["case"] for r in cards if r["case_pages"] == "no"}), 12)
        prints = {r["place"].split(",")[0]: (r["card_photos"], r["monthly_list"])
                  for r in cards if r["in_file"].startswith("photograph")}
        self.assertEqual(prints, {"Oak Ridge": ("blank or dashes", "photos"), "Shreveport": ("no", "physical specimen"),
                                  "Lakeland": ("of model", "model"), "Phoenix": ("yes", "photo"),
                                  "Harmon Field": ("yes", "photos"), "Danforth": ("no", "photo (by hand)")})
        missing = {r["place"].split(",")[0] for r in rows if r["described_not_in_file"] == "yes"}
        self.assertEqual(missing, {"Birmingham", "Black River Falls", "Morristown", "Maury Island",
                                   "Between Boise and Meridian"})
        forms = [r["form"] for r in cards]
        self.assertEqual([forms.count(x) for x in ("FTD 1963", "ATIC Jan 1952", "ATIC Sep 1952")], [26, 80, 4])
        text = (measure.HERE/"PHOTO-INDEX.md").read_text(encoding="utf8")
        self.assertIn("110 cards for 102 cases", text)


class PublicationChecks(unittest.TestCase):
    @staticmethod
    def rows(name):
        with (measure.HERE/name).open(encoding="ascii") as f:
            return list(csv.DictReader(f))

    def test_published_competitor_counts(self):
        html = (measure.HERE/"report.html").read_text(encoding="utf8")
        notes = (measure.HERE/"README.md").read_text(encoding="utf8")
        data = self.rows("list.csv")
        for words in sensitivity.TRIALS.values():
            for word in words:
                counts = [f'{int(r["higher"]):,} / {int(r["alternatives"]):,}'
                          for r in data if r["word"] == word]
                self.assertEqual(len(counts), 3)
                row = html.split("<td>"+word+"</td>")[1].split("</tr>")[0]
                self.assertIn("".join(f"<td>{v}</td>" for v in counts), row)
                self.assertIn("| "+word+" | "+" | ".join(counts)+" |", notes)

    def test_audit_summary(self):
        html = (measure.HERE/"report.html").read_text(encoding="utf8")
        for copy in "AB":
            spans = [r["span"] for r in self.rows("spacing.csv") if r["copy"] == copy]
            self.assertIn(f'{spans.count("-XXXXX-XXX-")} of {len(spans)} in {copy}',
                          html.replace(" settings in copy ", " in "))
        data = self.rows("wide-ranks.csv")
        for source, label in (("Dallas", "Dallas"), ("page29", "Telegram, p. 29"),
                              ("page52", "Teletype, p. 52")):
            for mode in ("raw", "centered"):
                r, = [r for r in data if r["word"] == "MAJOR"
                      and r["templates"] == source and r["mode"] == mode]
                cells = [label, mode.title(), r["pooled_rank"], r["best"],
                         r["first_alone"]+" / "+r["settings"]]
                self.assertIn("".join(f"<td>{x}</td>" for x in cells), html)


if __name__ == "__main__":
    unittest.main()
