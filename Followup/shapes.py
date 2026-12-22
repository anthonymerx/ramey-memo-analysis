"""Numerical period-template comparison. No text model or word list in the matcher."""
import itertools

import numpy as np

from period import samples

# These are the original nominal width, height and blur triples, in A pixels.
SETTINGS = ((25, 27, 6), (28, 29, 7.5), (24, 25, 5))
AX = np.arange(-18, 19, 3)
AY = np.arange(-21, 22, 3)
SHIFTS = np.array(list(itertools.product(range(-4, 5, 2), repeat=2)))
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXY"  # no Z in the source sample
WORDS = {9: ("VICTIMS", "REMAINS", "FINDING", "DETAILS"),
         24: ("WRECK", "STORY", "MAJOR"), 30: ("YOU", "WHO")}


def unit(x):
    z = x - x.mean(-1, keepdims=True)
    return z / np.maximum(np.linalg.norm(z, axis=-1, keepdims=True), 1e-12)


def project(ink, setting, x=AX, y=AY):
    """Gaussian weighted sums of observed ink at sample sites. Shared scale across letters."""
    w, h, sigma = setting
    kx = np.exp(-.5 * ((x[:, None] - np.arange(-9, 10) * (w / 16)) / sigma)**2)
    ky = np.exp(-.5 * ((y[:, None] - np.arange(-11, 12) * (h / 23)) / sigma)**2)
    return ky @ ink @ kx.T


def templates(replace="", source_page="29"):
    """Optionally replace specific Dallas letters with examples from another page."""
    ink, page, letter, _ = samples()
    source = {c: ink[(page == 6) & (letter == c)] for c in LETTERS}
    if replace:
        other, _, label, _ = samples(source_page)
        for c in replace:
            source[c] = other[label == c]
    if any(len(v) == 0 for v in source.values()):
        raise ValueError("No samples for a requested letter")
    averages = np.stack([source[c].mean(0) for c in LETTERS])
    return np.stack([unit(project(averages, setting).reshape(len(LETTERS), -1))
                     for setting in SETTINGS])


def correlate(patches, models):
    """patches: shift x cell x site. Return setting x cell x reference letter."""
    penalty = .0018 * (SHIFTS**2).sum(axis=1)
    data = unit(patches)
    return np.stack([(data @ m.T - penalty[:, None, None]).max(0) for m in models])


def simulated(ink, sigma, jitter, noise, seed, groups=None):
    """Synthetic stress only. Reuse fixed distortions across the three blur values."""
    rng = np.random.default_rng(seed)
    dx, dy = rng.integers(-jitter, jitter + 1, size=(2, len(ink)))
    # Hold source dimensions constant while changing blur, independently of templates.
    x, y = np.arange(-26, 27), np.arange(-29, 30)
    field = project(ink, (27, 28, sigma), x, y)
    peak = field.max((1, 2), keepdims=True)
    if groups is not None:
        # Add light spread from the two adjacent glyphs at the observed pitch.
        # A word boundary breaks adjacency. Keep original letter contrast and noise.
        left = np.flatnonzero(groups[1:] == groups[:-1])
        field[left] += project(ink[left+1], (27, 28, sigma), x-38.8, y)
        field[left+1] += project(ink[left], (27, 28, sigma), x+38.8, y)
    field /= peak
    field += rng.normal(0, noise, size=field.shape)
    yy = AY[:, None].ravel().repeat(len(AX)) + 29 - dy[:, None]
    xx = np.tile(AX, len(AY)) + 26 - dx[:, None]
    ids = np.arange(len(ink))[:, None]
    return np.stack([field[ids, yy + sy, xx + sx] for sx, sy in SHIFTS])


def controls(models, suffix="", neighbors=False):
    """Compare the first page of samples to references from the separate Dallas page."""
    ink, page, letter, group = samples(suffix)
    test = page == (29 if suffix == "29" else 5)
    actual = letter[test]
    ids = group[test]
    results, detail, pairs, known = [], [], [], []
    for sigma, (jitter, noise) in itertools.product((5, 7.5, 10), ((0, 0), (4, .10))):
        patches = simulated(ink[test], sigma, jitter, noise, 19470707, ids if neighbors else None)
        scores = correlate(patches, models).mean(0)
        predicted = np.array(list(LETTERS))[scores.argmax(1)]
        matches = actual == predicted
        for g in np.unique(ids):
            known.append((sigma, jitter, noise, g, "".join(actual[ids == g]), scores[ids == g]))
        exact = [matches[ids == g].all() for g in np.unique(ids)]
        c, m = LETTERS.index("C"), LETTERS.index("M")
        cm = np.where(scores[:, c] > scores[:, m], "C",
                      np.where(scores[:, c] < scores[:, m], "M", "?"))
        results.append([sigma, jitter, noise, len(matches), matches.sum(), len(exact), sum(exact),
                        *[v for ch in "CM" for v in
                          ((actual == ch).sum(), ((actual == ch) & (cm == ch)).sum())]])
        for i, (label, guess) in enumerate(zip(actual, predicted)):
            detail.append([sigma, jitter, noise, i+1, ids[i], label, guess,
                           round(float(scores[i, c] - scores[i, m]), 6)])
        if suffix or neighbors:
            continue
        # Recombine measured test letters in each proposed order. Sample the
        # empirical letter distributions by seeded resampling.
        rng = np.random.default_rng(19470708)
        for word in WORDS[9]:
            indices = np.stack([rng.choice(np.flatnonzero(actual == c0), 1000)
                                for c0 in word], axis=1)
            diff = scores[indices, codes("VICTIMS")] - scores[indices, codes("REMAINS")]
            full = diff.sum(1)
            omit = np.delete(diff, 2, axis=1).sum(1)
            pairs.append([sigma, jitter, noise, word, len(full), (full > 0).sum(),
                          (full < 0).sum(), (full == 0).sum(), (omit > 0).sum(),
                          (omit < 0).sum(), (omit == 0).sum(), (full * omit < 0).sum()])
    return results, detail, pairs, known


def codes(word):
    return np.array([LETTERS.index(c) for c in word])


def observe(image, track, centers, shear):
    # Sample parallel to the local trace, with the same shift bank as the controls.
    y, x = np.meshgrid(AY, AX, indexing="ij")
    patches = []
    for sx, sy in SHIFTS:
        col = np.rint(centers[:, None] - 760 + x.ravel() + shear*y.ravel() + sx).astype(int)
        row = np.rint(track[col] + y.ravel() + sy).astype(int)
        patches.append(-image[row, col])
    return np.stack(patches)


def score_word(scores, word):
    return scores[..., np.arange(len(word)), codes(word)]


def compare(image, track, centers, mask, models):
    """Keep all fits. Compare raw correlations and an explicitly separate centering choice."""
    for shear in (0, .10):
        raw = correlate(observe(image, track, centers, shear), models)
        baseline = raw[:, mask].mean(1, keepdims=True)
        for correction, cube in (("raw", raw), ("centered", raw-baseline)):
            for index, setting in enumerate(SETTINGS):
                scores = cube[index] * 1000
                first = scores[8:15]
                delta = score_word(first, "VICTIMS") - score_word(first, "REMAINS")
                top = "".join(LETTERS[i] for i in first.argmax(1))
                values = [score_word(scores[start-1:], w).mean()
                          for start, options in WORDS.items() for w in options]
                yield [shear, correction, *setting, top,
                       *[round(float(z), 4) for z in (delta.mean(), np.delete(delta, 2).mean(),
                                                       *delta, *values)]], scores
