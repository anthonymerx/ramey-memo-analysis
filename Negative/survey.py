"""Plant every candidate and count how often MAJOR wins as it does on the memo. See SURVEY-PLAN.md.

Usage: python survey.py WIDE [--save]   (the larger dictionary)
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from implant import HERE, STRIPS, Page, Shifted, memo_line, plant
from sensitivity import SHARED, read_words
from shapes import codes
from spacing import save

LEAD = (12.8882, 2.5303)
EACH, MAJOR = 20, 2000


def job(args):
    source, sigma, words, seed, target = args
    page = Page(source)
    with np.load(HERE/"paper.npz", allow_pickle=False) as f:
        paper = Shifted(f["main"], STRIPS["main"])
    rng = np.random.default_rng(seed)
    return np.stack([plant(rng, paper, STRIPS["main"], page, w, sigma, target)[0] for w in words]).astype("f4")


def survey(pool, source, sigma, target, workers=12):
    have = set(Page(source).bank)
    usable = [w for w in pool if set(w) <= have and w != "MAJOR"]
    planted = [w for w in usable for _ in range(EACH)] + ["MAJOR"]*MAJOR
    parts = np.array_split(np.array(planted), 120)
    with ProcessPoolExecutor(workers) as ex:
        cubes = np.concatenate(list(ex.map(job, [(source, sigma, list(map(str, p)), [19470709, i], target)
                                                 for i, p in enumerate(parts)])))
    base = cubes[:-MAJOR].mean((0, 1))
    ids = np.array([codes(w) for w in pool])
    m = pool.index("MAJOR")
    event = np.ones(len(planted), bool)
    first = []
    for data, lead in ((cubes, LEAD[0]), (cubes-base, LEAD[1])):
        margin = np.empty(len(planted))
        for s in range(0, len(planted), 2000):
            block = data[s:s+2000]
            total = sum(block[:, j][:, ids[:, j]] for j in range(5))/5
            mine = total[:, m].copy()
            total[:, m] = -np.inf
            margin[s:s+2000] = mine-total.max(1)
        event &= margin >= lead
        first.append(margin > 0)
    names = np.array(planted)
    is_major = names == "MAJOR"
    hits = {w: int(n) for w, n in zip(*np.unique(names[event & ~is_major], return_counts=True))}
    mine = event[is_major].mean()
    rest = sum(hits.values())/EACH
    row = [source, sigma, len(usable), round(float(mine), 4), sum(hits.values()), round(rest, 3),
           round(float(mine/(mine+rest)), 3) if mine+rest else "",
           round(float(first[0][is_major].mean()), 3), round(float(first[1][is_major].mean()), 3)]
    return row, hits


if __name__ == "__main__":
    pool = sorted({w for w in read_words(sys.argv[1], wide=True) if len(w) == 5 and set(w) <= set(SHARED)} | {"MAJOR", "WRECK"})
    target, _ = memo_line()
    rows, words = [], []
    # --measured: the blur measured in blur.py and the upper end of its interval, for each source page
    measured = "--measured" in sys.argv
    plan = [("5", 5.5), ("5", 6.5), ("29", 4.5), ("29", 6)] if measured else [(p, s) for s in (7.5, 5, 10) for p in ("5", "29")]
    for source, sigma in plan:
        row, hits = survey(pool, source, sigma, target)
        rows.append(row)
        words += [[source, sigma, w, n, EACH] for w, n in sorted(hits.items(), key=lambda t: (-t[1], t[0]))]
        print(*row, dict(sorted(hits.items(), key=lambda t: -t[1])[:15]), flush=True)
    if "--save" in sys.argv:
        tail = "-measured" if measured else ""
        save(f"survey{tail}.csv", "page blur other_words event_rate_major events_other sum_of_rates_other share_major major_first_raw major_first_centered", rows)
        save(f"survey-words{tail}.csv", "page blur planted events trials", words)
