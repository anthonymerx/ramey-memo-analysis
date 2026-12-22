"""Check the stored results without the TIFF files."""
import csv
import hashlib
import sys
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import copies
import letters
import spacing as sp

ROOT = HERE.parent / "Replication"


def read(path):
    with path.open(encoding="ascii") as f:
        return list(csv.reader(f))[1:]


def same(a, b):
    """Text and counts must match. Numbers may differ in the last decimals."""
    for x, y in zip(a, b, strict=True):
        try:
            if abs(float(x)-float(y)) > 2e-3:
                return False
        except ValueError:
            if str(x) != str(y):
                return False
    return True


class Negative(unittest.TestCase):
    def test_protocols_unchanged(self):
        for name, digest in (("PROTOCOL.md", "0483e4fdd0f319f60b3b68b274da3901d32be3dbcadfddc64d7446928a1f7f69"),
                             ("ADDED.md", "dea8ff95f11f12e75d3ef6d3d5434d8f48f335858e2231cd28600b340bd49eeb")):
            self.assertEqual(hashlib.sha256((HERE/name).read_bytes()).hexdigest(), digest)

    def test_same_settings_as_first_study(self):
        with np.load(ROOT/"row-inputs.npz", allow_pickle=False) as f:
            images = f["luminance"].astype(float)
        new = [[c, *r] for c, image in zip("AB", images) for r in sp.settings(image)]
        for a, b in zip(new, read(ROOT/"spacing-settings.csv"), strict=True):
            self.assertTrue(same(a, b), (a, b))

    def test_stored_bands_give_stored_rows(self):
        stored, strip = read(HERE/"settings.csv"), read(HERE/"hidden.csv")
        with np.load(HERE/"bands.npz", allow_pickle=False) as f:
            for key in f.files:
                name, mode = key.split("_")
                image = f[key].astype(float)
                old = [r[2:] for r in stored if r[:2] == [name, mode]]
                for a, b in zip(sp.settings(image), old, strict=True):
                    self.assertTrue(same(a, b), (key, a, b))
                old = [r[2:] for r in strip if r[:2] == [name, mode]]
                for a, b in zip(sp.hidden(image), old, strict=True):
                    self.assertTrue(same(a, b), (key, a, b))

    def test_summary_counts(self):
        rows = read(HERE/"settings.csv")
        for r in read(HERE/"summary.csv"):
            if r[9] == "no result":
                self.assertLess(float(r[8]), 1)
                continue
            spans = [q[-1][22:33] for q in rows if q[:2] == r[:2]]
            self.assertEqual((len(spans), sum(s == sp.PATTERN for s in spans)), (81, int(r[9])))

    def test_registration_recovers_a_known_warp(self):
        ref = sp.picture(ROOT/"original"/"memo.jpg")
        y, x = np.mgrid[:3600, :9600].astype(float)
        t = np.radians(1.1)
        u = (np.cos(t)*(y-1800)+np.sin(t)*(x-4800))/3.1+485
        v = (-np.sin(t)*(y-1800)+np.cos(t)*(x-4800))/3.1+1488
        big = sp.sample(ref, u, v)
        big = np.where(np.isnan(big), np.nanmean(big), big)[::-1].astype("f4")
        turned, A, _, n, _, res, _ = sp.register(ref, big, True)
        with np.load(ROOT/"row-inputs.npz", allow_pickle=False) as f:
            truth = f["luminance"][0].astype(float)
        self.assertGreaterEqual(n, 60)
        self.assertLess(res, .5)
        self.assertGreater(np.corrcoef(sp.band(turned, A).ravel(), truth.ravel())[0, 1], .98)

    def test_copies(self):
        for a, b in zip(copies.table(), read(HERE/"copies.csv"), strict=True):
            self.assertTrue(same(a, b), (a, b))

    def test_letters_use_the_follow_up_grids(self):
        cases = list(letters.negative())
        self.assertEqual([c[2] for c in cases], ["global", "local", "outside", "hand"])
        for _, _, _, _, x, _ in cases:
            self.assertGreaterEqual(len(x), 49)


class Planted(unittest.TestCase):
    def test_plans_unchanged(self):
        for name, digest in (("IMPLANT-PLAN.md", "08c66aad2a066e9c09108c78168ad10996f5cf36dcc636c108fcb6d429924811"),
                             ("BLUR-PLAN.md", "eef1a1f81ce6487b6191262973f16dc618308fb7ab26adcedb901bf4317d33da"),
                             ("SURVEY-PLAN.md", "3a4d306618e2587d0373150b52f61c36aaebf31c8434e95193947a0d5a6fbf3e")):
            self.assertEqual(hashlib.sha256((HERE/name).read_bytes()).hexdigest(), digest)

    def test_first_trials_repeat(self):
        """Replay the first trials at the matched blur from the stored seed and words."""
        import implant as im
        from sensitivity import SHARED
        detail = [r for r in read(HERE/"implant-detail.csv") if r[0] == "5" and r[3] == "raw" and r[4] == "5"]
        planted = [r[6] for r in detail]
        rng = np.random.default_rng(19470708)
        rng.choice(1322, 600)      # the original draw: 600 of the 1,322 words page 5 can spell
        with np.load(HERE/"paper.npz", allow_pickle=False) as f:
            paper = im.Shifted(f["main"], im.STRIPS["main"])
        page, (target, _) = im.Page("5"), im.memo_line()
        listed = sorted({w for w in planted if set(w) <= set(SHARED)} | {"MAJOR", "WRECK", "STORY"})
        ids = np.array([im.codes(w) for w in listed])
        for row in detail[:40]:
            cube, _ = im.plant(rng, paper, im.STRIPS["main"], page, row[6], 7.5, target)
            total = sum(cube[j, ids[:, j]] for j in range(5))/5
            rank = 1+int((total > total[listed.index(row[6])]).sum())
            # Ranked against fewer words here, so the rank can only be better.
            self.assertLessEqual(rank, int(row[7]))
            if row[8] in listed:
                self.assertEqual(listed[int(total.argmax())], row[8])

    def test_published_table(self):
        rows = {tuple(r[:5]): r for r in read(HERE/"implant.csv")}
        get = lambda page, mode, word, col: int(rows[(page, "main", "7.5", mode, word)][col])
        self.assertEqual([get(p, "raw", "random 5", 6) for p in ("5", "29")], [74, 53])
        self.assertEqual([get(p, "raw", "random 5", 7) for p in ("5", "29")], [224, 182])
        self.assertEqual([get(p, m, "random 5", 8) for p in ("5", "29") for m in ("raw", "centered")], [0, 3, 0, 7])
        for word, want in (("WRECK", [13, 6, 8, 6]), ("VICTIMS", [11, 6, 108, 34]), ("REMAINS", [169, 169, 237, 231])):
            self.assertEqual([get(p, m, word, 11) for p in ("5", "29") for m in ("raw", "centered")], want)
        detail = read(HERE/"implant-detail.csv")
        first = sum(r[0] == "5" and r[3] == "raw" and r[4] == "5" and r[7] == "1" for r in detail)
        self.assertEqual(first, 74)

    def test_survey_arithmetic(self):
        for tail in ("", "-measured"):
            for r in read(HERE/f"survey{tail}.csv"):
                events = sum(int(w[3]) for w in read(HERE/f"survey-words{tail}.csv") if w[:2] == r[:2])
                self.assertEqual(events, int(r[4]))
                mine, rest = float(r[3]), int(r[4])/20
                self.assertAlmostEqual(mine/(mine+rest), float(r[6]), 3)

    def test_blur(self):
        """The check passed, and a fresh fit of the stored spectra agrees with the stored result."""
        import blur
        rows = read(HERE/"blur.csv")
        for _, page, true, sigma, *_ in (r for r in rows if r[0] == "check"):
            self.assertLessEqual(abs(float(sigma)-float(true)), 1)
        memo = {r[1]: float(r[3]) for r in rows if r[0] == "memo"}
        self.assertEqual(memo, {"5": 5.5, "29": 4.5})
        rng = np.random.default_rng(1)
        lines = np.loadtxt(HERE/"blur-lines.csv", delimiter=",", skiprows=1)
        self.assertEqual(lines.shape, (135, 8))
        result, _, _ = blur.estimate(lines, blur.grain_windows(rng), {p: blur.model(p, rng) for p in memo}, rng, 200)
        for page, sigma in memo.items():
            self.assertLessEqual(abs(result[page][0]-sigma), 1)


if __name__ == "__main__":
    unittest.main()
