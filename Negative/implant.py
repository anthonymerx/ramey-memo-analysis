"""Plant known words in blank paper on the scan of the negative. See IMPLANT-PLAN.md.

Usage: python implant.py WORDS [--save]
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "Replication"), str(HERE.parent / "Followup")]
import geometry as geo
from measure import grids, spacing
from period import samples
from sensitivity import SHARED, read_words
from shapes import AX, AY, LETTERS, SETTINGS, SHIFTS, codes, correlate, observe, project, templates
from spacing import save

PITCH, SIZE = 38.8, (27, 28)
STRIPS = {"main": (403, 1700, 2600), "second": (905, 1700, 2400)}
BLURS, NAMED = (3, 5, 7.5, 10, 12.5), ("MAJOR", "WRECK", "STORY", "VICTIMS", "REMAINS", "FINDING")
# Dallas letters, common list, from ranks.csv for copy N: rank raw, rank centred
MEMO = {"MAJOR": (1, 1), "WRECK": (548, 851), "VICTIMS": (165, 82), "REMAINS": (12, 22), "FINDING": (6, 1)}
MARGIN = (15.6226, 10.1754)
MATCHED = 7.5               # blur whose average best-letter correlation is nearest to the memo's, main strip
HALF, PAD = 58, 60          # rows above and below the centre, columns beside the word


def memo_line():
    """Contrast of slots 24 to 28 and best-letter correlation of the marked slots of line 2."""
    with np.load(HERE/"bands.npz", allow_pickle=False) as f:
        image = f["All-70B_all"].astype(float)
    track = geo.trace(image)
    p = geo.prof(image, track)
    name, grid = next(iter(grids(p)))
    x, rows = spacing(p, name, grid)
    pattern = next(r[5] for r in rows if r[:2] == [0, 1])
    contrast = geo.smooth(p, 12)[np.rint(x).astype(int)-760]
    marked = np.array([c == "X" for c in pattern])
    best = np.mean([correlate(observe(image, track, x, s), MODELS).max(-1)[:, marked].mean() for s in (0, .10)])
    return float(contrast[23:28].mean()), float(best)


def field(glyphs, sigma, offsets):
    """Darkness of a word on its own canvas, before scaling."""
    n = len(glyphs)
    width = int(np.ceil(n*PITCH))+2*PAD
    y, x = np.arange(-HALF, HALF+1), np.arange(width)
    out = np.zeros((len(y), width))
    for i, (g, (dx, dy)) in enumerate(zip(glyphs, offsets)):
        centre = PAD+PITCH*(i+.5)
        out += project(g, (*SIZE, sigma), x-centre-dx, y-dy)
    return out


def contrast_at(patch, centres):
    v = geo.filt(patch, 12, 29, 5)[HALF]
    return geo.smooth(v, 12)[np.rint(centres).astype(int)]


class Page:
    def __init__(self, suffix):
        ink, page, letter, _ = samples("29" if suffix == "29" else "")
        keep = page == int(suffix)
        self.bank = {c: ink[keep & (letter == c)].astype(float) for c in np.unique(letter[keep])}


def plant(rng, scan, strip, page, word, sigma, target):
    """Letter scores for one planted word: mean over 6 settings, times 1000."""
    cy, x0, x1 = strip
    n = len(word)
    left = int(rng.integers(x0, x1-int(n*PITCH)))-PAD
    glyphs = [page.bank[c][rng.integers(len(page.bank[c]))] for c in word]
    f = field(glyphs, sigma, rng.integers(-2, 3, size=(n, 2)))
    centres = PAD+PITCH*(np.arange(n)+.5)
    f *= target/contrast_at(-f, centres).mean()
    paper = scan[cy-HALF:cy+HALF+1, left:left+f.shape[1]]
    image = paper-f
    track = np.full(f.shape[1], float(HALF))
    # observe() subtracts 760 from column positions
    cubes = [correlate(observe(image, track, centres+760, s), MODELS) for s in (0, .10)]
    cube = np.concatenate(cubes)
    return cube.mean(0)*1000, float(cube.max(-1).mean())


def rank(total, index):
    order = total[index]
    others = np.delete(total, index)
    return int((others > order).sum())+1, float(order-others.max())


def job(args):
    """One source page, strip and blur. Has its own seed, so the order of jobs does not matter."""
    source, strip_name, sigma, words, target, best = args
    page, strip = Page(source), STRIPS[strip_name]
    have = set(page.bank)
    with np.load(HERE/"paper.npz", allow_pickle=False) as f:
        paper = Shifted(f[strip_name], strip)
    rng = np.random.default_rng(19470708)
    rows, blur = [], []
    for length in (5, 7):
        named = [w for w in NAMED if len(w) == length]
        pool = sorted({w for w in words if len(w) == length and set(w) <= set(SHARED)} | set(named))
        index = {w: i for i, w in enumerate(pool)}
        ids = np.array([codes(w) for w in pool])
        draws = [("random", w) for w in rng.choice([w for w in pool if set(w) <= have], 600)]
        draws += [(w, w) for w in named if set(w) <= have for _ in range(300)]
        scored = [plant(rng, paper, strip, page, w, sigma, target) for _, w in draws]
        cubes = np.stack([s for s, _ in scored])
        base = cubes[:600].mean((0, 1))
        corr = np.mean([c for _, c in scored[:600]])
        hits = np.mean([(s.argmax(1) == codes(w)).mean() for (s, _), (_, w) in zip(scored[:600], draws)])
        blur.append([source, strip_name, sigma, length, round(float(corr), 4), round(best, 4), round(float(hits), 3)])
        for mode, data in (("raw", cubes), ("centered", cubes-base)):
            sums = sum(data[:, j, ids[:, j]] for j in range(length))/length
            for (kind, w), total in zip(draws, sums):
                r, _ = rank(total, index[w])
                second, first = np.sort(total)[-2:]
                rows.append([source, strip_name, sigma, mode, length, kind, w, r, pool[int(total.argmax())],
                             round(float(first-second), 3)])
    return rows, blur


def run(words):
    from concurrent.futures import ProcessPoolExecutor
    target, best = memo_line()
    print("memo contrast", round(target, 2), "best-letter correlation", round(best, 4), flush=True)
    jobs = [(p, s, b, words, target, best) for p in ("5", "29") for s in STRIPS for b in BLURS]
    rows, blur = [], []
    with ProcessPoolExecutor(10) as pool:
        for a, b in pool.map(job, jobs):
            rows += a
            blur += b
    return rows, blur


class Shifted:
    """Index the stored strip of paper with page coordinates."""
    def __init__(self, data, strip):
        self.data, self.top, self.left = data.astype(float), strip[0]-HALF, strip[1]-PAD

    def __getitem__(self, key):
        r, c = key
        out = self.data[r.start-self.top:r.stop-self.top, c.start-self.left:c.stop-self.left]
        assert out.shape == (r.stop-r.start, c.stop-c.start)
        return out


def summary(rows):
    out = []
    keys = sorted({tuple(r[:4]) for r in rows}, key=str)
    for key in keys:
        part = [r for r in rows if tuple(r[:4]) == key]
        mode = key[3] == "centered"
        for length in (5, 7):
            rnd = [r for r in part if r[4] == length and r[5] == "random"]
            other = [r for r in rnd if r[6] != "MAJOR"]
            false = sum(r[8] == "MAJOR" for r in other)
            strong = sum(r[8] == "MAJOR" and r[9] >= MARGIN[mode] for r in other)
            out.append([*key, f"random {length}", len(rnd), sum(r[7] == 1 for r in rnd), sum(r[7] <= 10 for r in rnd),
                        false if length == 5 else "", strong if length == 5 else "", "", ""])
        for w in NAMED:
            mine = [r for r in part if r[5] == w]
            if mine:
                memo = MEMO.get(w, ("", ""))[mode]
                low = sum(r[7] >= memo for r in mine) if memo else ""
                out.append([*key, w, len(mine), sum(r[7] == 1 for r in mine), sum(r[7] <= 10 for r in mine),
                            sum(r[8] == "MAJOR" for r in mine) if w != "MAJOR" else "", "", memo, low])
    return out


MODELS = templates()

if __name__ == "__main__":
    rows, blur = run(read_words(sys.argv[1]))
    table = summary(rows)
    if "--save" in sys.argv:
        save("implant-blur.csv", "page strip blur length planted_correlation memo_correlation letters_right", blur)
        detail = [r for r in rows if r[1] == "main" and r[2] == MATCHED and r[5] == "random"]
        save("implant-detail.csv", "page strip blur mode length kind planted rank first lead", detail)
        save("implant.csv", "page strip blur mode planted trials first top_ten major_first major_first_with_memo_lead memo_rank as_low_as_memo", table)
    for r in blur:
        print(*r)
    for r in table:
        print(*r)
