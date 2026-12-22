"""Registration and sensitivity checks using the frozen row and legacy scores."""
import hashlib
import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "Replication"
sys.path.insert(0, str(ROOT))
import geometry as geo
from wording_checks import words_hash

OUTSIDE = (1660, 2290)


def outside_grid(profile, bounds=OUTSIDE):
    """Estimate pitch and phase from fully visible 101-pixel windows only."""
    lo, hi = bounds
    xs = np.arange(820, 2930)
    keep = (xs + 50 < lo) | (xs - 50 > hi)
    # Mask before filtering, too. Prefix sums must not depend on withheld values.
    visible = profile.copy()
    visible[lo-760:hi-759] = 0
    signal = (visible - geo.smooth(visible, 50))[xs[keep]-760]
    pitch = np.arange(25, 55, .025)
    z = np.exp(2j*np.pi*xs[keep]/pitch[:, None]) @ signal
    best = np.abs(z).argmax()
    phase = np.angle(z[best]) * pitch[best] / (2*np.pi)
    loc = phase + pitch[best]*np.arange(135)
    return loc[(loc > 780) & (loc < 2960)]


def outside_cutoff(profile, grid, bounds=OUTSIDE):
    lo, hi = bounds
    centers = np.rint(grid).astype(int)
    good = (centers + 12 < lo) | (centers - 12 > hi)
    visible = profile.copy()
    visible[lo-760:hi-759] = 0
    return geo.threshold(geo.smooth(visible, 12)[centers[good]-760])


def grids(p):
    # Align the global lattice as before. Estimate local phase on overlapping
    # windows without rounding several different slots to one local maximum.
    x = geo.grid(p)
    h = x[1] - x[0]
    xs = np.arange(820, 2930)
    signal = (p - geo.smooth(p, 50))[xs-760]
    phasor = np.exp(2j*np.pi*(xs-x[0])/h) * signal
    weights = np.exp(-.5*((xs[None, :] - x[:, None])/(6*h))**2)
    curved = x + np.angle(weights @ phasor)*h/(2*np.pi)
    for name, centers in (("global", x), ("local", curved), ("outside", outside_grid(p))):
        if np.any(np.diff(centers) <= 0):
            raise ValueError(f"Non-monotonic grid: {name}")
        yield name, centers


def spacing(p, name, grid, cutoff=None):
    start = int(np.abs(grid-930).argmin())
    centers = grid[start:start+52]
    cut = cutoff
    if cut is None:
        if name == "outside":
            cut = outside_cutoff(p, grid)
        else:
            cut = geo.threshold(geo.smooth(p, 12)[np.rint(grid).astype(int)-760])
    if len(centers) != 52 or centers[0] < 900 or centers[-1] > 2935:
        raise ValueError("Grid no longer covers line 2")
    # Perturb only the measurement, holding the reference cutoff and grid fixed.
    rows = []
    for shift, scale in itertools.product((-8, -4, 0, 4, 8), (.75, 1, 1.25)):
        contrast = geo.smooth(p, 12)[np.rint(centers+shift).astype(int)-760]
        ink = contrast > cut*scale
        pattern = "".join("X" if v else "-" for v in ink)
        rows.append([shift, scale, round(float(cut*scale), 4), pattern[22:33],
                     pattern[8:15], pattern, *np.round(contrast[22:33]/cut, 4)])
    return centers, rows


def hidden_fits(image, bounds):
    """Hide a full image strip before fitting horizontal AND vertical geometry."""
    lo, hi = bounds
    xs = np.arange(image.shape[1])+760
    keep = (xs < lo) | (xs > hi)
    masked = image.copy()
    masked[:, ~keep] = image[:, keep].mean()
    trace = geo.trace(masked)
    profile = geo.prof(masked, trace)
    grid = outside_grid(profile, bounds)
    cutoff = outside_cutoff(profile, grid, bounds)
    yield "trace", trace, grid, cutoff
    bridge = trace.copy()
    bridge[~keep] = np.interp(xs[~keep], xs[keep], trace[keep])
    yield "straight", bridge, grid, cutoff


def hidden_checks():
    with np.load(ROOT/"row-inputs.npz", allow_pickle=False) as f:
        images = f["luminance"].astype(float)
    for copy, image in zip("AB", images):
        visible = geo.trace(image)
        for bounds in ((1750, 2200), OUTSIDE):
            for method, track, grid, cut in hidden_fits(image, bounds):
                # Reintroduce the pixels for measurement after locking the fit.
                x, rows = spacing(geo.prof(image, track), "hidden", grid, cut)
                span = next(r[3] for r in rows if r[:2] == [0, 1])
                columns = np.rint(x[22:33]).astype(int)-760
                offset = np.max(np.abs(track[columns]-visible[columns]))
                yield [copy, *bounds, method, round(float(grid[1]-grid[0]), 3),
                       round(float(cut), 4), round(float(offset), 2), span,
                       sum(r[3] == "-XXXXX-XXX-" for r in rows), len(rows)]


def frames():
    with np.load(ROOT/"row-inputs.npz", allow_pickle=False) as f:
        images = f["luminance"].astype(float)
    legacy = json.loads((ROOT/"shape-inputs.json").read_text())
    for label, image in zip("AB", images):
        track = geo.trace(image)
        p = geo.prof(image, track)
        for name, grid in grids(p):
            x, rows = spacing(p, name, grid)
            yield label, image, name, track, x, rows
        # Only the first 49 positions are used for the hand grid. The final
        # annotated point of the old track lies near the end of the line.
        x = np.array(legacy["X"][0][5:54])+730
        u, v = np.array(legacy["lines"][0]).T
        hand = np.interp(np.arange(image.shape[1])+30, u, v)-30
        yield label, image, "hand", hand, x, []


def original():
    frozen = json.loads((ROOT/"shape-inputs.json").read_text())
    return np.rint(np.array(frozen["score"])*100).astype(np.int64).sum(0)


def score(tile, word):
    return tile[np.arange(len(word)), [ord(c)-65 for c in word]]


def alternatives():
    values = original()
    for line, cell, words in [(2, 13, "VICTIMS REMAINS FINDING DETAILS"),
                              (2, 28, "WRECK STORY MAJOR"), (2, 34, "YOU WHO"),
                              (7, 45, "WHICH WOULD"), (7, 51, "WERE HAVE WORK"),
                              (10, 37, "TEMPLE TEMPEL")]:
        i = [2, 3, 4, 5, 6, 7, 8, 10].index(line)
        for word in words.split():
            tile = values[i, cell:cell+len(word)]
            val = score(tile, word)
            ranks = (tile > val[:, None]).sum(1)+1
            top = "".join(chr(65+j) for j in tile.argmax(1))
            yield [line, cell, word, round(float(val.mean()/200), 4),
                   top, " ".join(map(str, ranks))]


def reversals(path):
    """Compare every unordered seven-letter pair, including exact ties."""
    entries = Path(path).read_text(encoding="utf8").lower().strip().splitlines()
    if hashlib.sha256(("\n".join(entries)+"\n").encode()).hexdigest() != words_hash:
        raise ValueError("Wrong original word list")
    words = [w.upper() for w in entries if len(w) == 7]
    tile = original()[0, 13:20]
    rates = np.stack([score(tile, w) for w in words])
    left, right = np.triu_indices(len(words), 1)
    total = rates.sum(1)
    full = total[left]-total[right]
    target = score(tile, "VICTIMS")-score(tile, "REMAINS")
    nflip = np.zeros(len(left), dtype=int)
    for j in range(7):
        difference = rates[left, j]-rates[right, j]
        after = full-difference
        flip = full*after < 0
        nflip += flip
        # Match the direction up to swapping the pair, and compare the sizes
        # of BOTH margins, using the same denominator before and after as the target.
        large = flip & (np.abs(full) >= abs(target.sum())) & (
            np.abs(after) >= abs(target.sum()-target[2]))
        yield [j+1, len(full), (full == 0).sum(), (after == 0).sum(),
               flip.sum(), large.sum()]
    yield ["any", len(full), (full == 0).sum(), "", (nflip > 0).sum(), ""]
    yield ["exactly_one", len(full), (full == 0).sum(), "", (nflip == 1).sum(), ""]


def reference_counts():
    """Recover equal-length distributions from the first release, restoring exclusions."""
    rates = original()[0]
    with np.load(ROOT/"reference-scores.npz", allow_pickle=False) as ref:
        for cell, anchor, options in [(13, "VICTIMS", "VICTIMS REMAINS FINDING DETAILS"),
                                      (28, "STORY", "WRECK STORY MAJOR"),
                                      (34, "YOU", "YOU WHO")]:
            tile = rates[cell:cell+len(anchor)]
            base = ref[f"L2_cell{cell}_{anchor}"]
            pool = np.append(base, score(tile, anchor).sum())
            for w in options.split():
                # Verified against the hashed list in the optional pass.
                included = int(w != "WRECK")
                val = score(tile, w).sum()
                if included and val not in pool:
                    raise ValueError(f"Missing entry: {w}")
                yield [cell, w, round(float(val/(200*len(w))), 4), len(pool)-included,
                       (pool > val).sum(), (pool == val).sum()-included]


def list_checks(path, period_scores, alphabet):
    """Full-list competitor names, plus period ranks on the available alphabet."""
    words = [w.upper() for w in Path(path).read_text(encoding="utf8").strip().splitlines()]
    rates = original()[0]
    for j, w, _, count, above, equal in reference_counts():
        others = [s for s in words if len(s) == len(w) and s != w]
        tile = rates[j:j+len(w)]
        scores = np.array([score(tile, s).sum() for s in others])
        val = score(tile, w).sum()
        np.testing.assert_array_equal([len(others), (scores > val).sum(), (scores == val).sum()],
                                      [count, above, equal])
        yield ["modern", j, w, count, above, equal, others[scores.argmax()]]
        # Both grids count the same slots here. Hand-grid cell 5 = automatic slot 1.
        valid = [s for s in others if set(s) <= set(alphabet)]
        for mode, matrix in period_scores.items():
            tile = matrix[j-5:j-5+len(w)]
            vals = np.array([score(tile, s).sum() for s in valid])
            value = score(tile, w).sum()
            yield [mode, j, w, len(valid), (vals > value).sum(), (vals == value).sum(),
                   valid[vals.argmax()]]


def known_words(path, known, alphabet):
    """Score known stretches against the same filtered list as the photo."""
    pool = {}
    for w in Path(path).read_text(encoding="utf8").upper().strip().splitlines():
        if set(w) <= set(alphabet):
            pool.setdefault(len(w), []).append(w)
    for sigma, jitter, noise, group, actual, scores in known:
        matrix = np.rint(scores*1e7).astype(np.int64)
        val = score(matrix, actual).sum()
        choices = pool.get(len(actual), [])
        listed = actual in choices
        others = [s for s in choices if s != actual]
        vals = np.array([score(matrix, w).sum() for w in others])
        above, equal = (vals > val).sum(), (vals == val).sum()
        yield [sigma, jitter, noise, group, len(actual), int(listed), len(others),
               above, equal, int(listed and not (above or equal))]


def omissions(by_mode):
    """Is either new candidate's advantage explained by just one cell?"""
    matrices = {"modern": original()[0, 5:54]/200}
    for mode, values in by_mode.items():
        matrices[mode] = np.mean(values, axis=0)
    for mode, matrix in matrices.items():
        for cell, w, comparator in [(13, "FINDING", "VICTIMS"), (13, "FINDING", "REMAINS"),
                                    (28, "MAJOR", "WRECK"), (34, "WHO", "YOU")]:
            tile = matrix[cell-5:cell-5+len(w)]
            delta = score(tile, w) - score(tile, comparator)
            for pos in range(len(w)+1):
                margin = np.delete(delta, pos-1).mean() if pos else delta.mean()
                yield [mode, cell, w, comparator, pos or "none", round(float(margin), 4)]


def five_letter_test(path, known):
    """Recombine known test letters and check the ranking against the usable list plus WRECK."""
    words = [w.upper() for w in Path(path).read_text(encoding="utf8").splitlines() if len(w) == 5]
    for (sigma, jitter, noise), group in itertools.groupby(known, key=lambda r: r[:3]):
        batch = list(group)
        labels = np.array(list("".join(r[4] for r in batch)))
        scores = np.rint(np.concatenate([r[5] for r in batch])*1e7).astype(np.int64)
        bank = {c: np.flatnonzero(labels == c) for c in np.unique(labels)}
        pool = [s for s in words if set(s) <= set(bank)]
        if "WRECK" in pool or "MAJOR" not in pool:
            raise ValueError("Unexpected comparison pool")
        pool.append("WRECK")
        # Fix the source glyphs across settings and reuse positions for all competitors.
        rng = np.random.default_rng(19470709)
        ids = np.array([[rng.choice(bank[c]) for c in w] for w in pool])
        letters = np.array([[ord(c)-65 for c in w] for w in pool])
        totals = sum(scores[ids[:, j, None], letters[None, :, j]] for j in range(5))
        top = totals.argmax(1)
        ties = (totals == totals.max(1, keepdims=True)).sum(1) > 1
        delta = totals[:, pool.index("MAJOR")] - totals[:, pool.index("WRECK")]
        neither = ~np.isin(pool, ["MAJOR", "WRECK"])
        for name in ("STORY", "neither"):
            select = neither if name == "neither" else np.array(pool) == name
            # STORY appears on its own and is also a member of the 'neither' set.
            yield [sigma, jitter, noise, name, len(pool), select.sum(),
                   (select & (top == np.arange(len(pool))) & ~ties).sum(),
                   (select & (top == pool.index("MAJOR")) & ~ties).sum(),
                   (select & (top == pool.index("WRECK")) & ~ties).sum(),
                   (select & ties).sum(), (select & (delta > 0)).sum(),
                   (select & (delta < 0)).sum(), (select & (delta == 0)).sum()]
        # For the two targets, replace a single arbitrary draw with every
        # combination of available letters. Chunk to avoid a large dense array.
        for word in ("MAJOR", "WRECK"):
            combos = np.array(list(itertools.product(*(bank[c] for c in word))))
            chunks = []
            for start in range(0, len(combos), 256):
                ids = combos[start:start+256]
                vals = sum(scores[ids[:, j, None], letters[None, :, j]] for j in range(5))
                truth = vals[:, pool.index(word)]
                best = vals.max(1)
                unique = (vals == best[:, None]).sum(1) == 1
                m = vals[:, pool.index("MAJOR")]
                w = vals[:, pool.index("WRECK")]
                chunks.append([((truth == best) & unique).sum(), ((m == best) & unique).sum(),
                               ((w == best) & unique).sum(), (~unique).sum(), (m > w).sum(),
                               (m < w).sum(), (m == w).sum()])
            yield [sigma, jitter, noise, word, len(pool), len(combos), *np.sum(chunks, axis=0)]
