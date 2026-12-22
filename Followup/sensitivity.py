"""Tests of the dependence of the line 2 comparisons on references and word lists."""
import hashlib
from pathlib import Path

import numpy as np

from measure import original, score, words_hash
from shapes import LETTERS


# Page 29 lacks Q. None of the reference samples contains Z. Restrict every
# scoring method to the same alphabet before comparing ranks across methods.
SHARED = LETTERS.replace("Q", "")
# Page 52 has no H, J, Q, X or Z. Those letters stay with Dallas in that comparison.
PAGE52 = "".join(c for c in SHARED if c not in "HJX")
REPLACEMENTS = {"Dallas": ("", "29"), "J29": ("J", "29"), "K29": ("K", "29"), "JK29": ("JK", "29"),
                "page29": (SHARED, "29"), "page52": (PAGE52, "52")}
WIDE_HASH = "9f513f1ceadb6a01c5485b7dbdfd5118dc66cd70b59cae2851292112d4066a32"
TRIALS = {9: ("FINDING", "REMAINS", "VICTIMS"), 24: ("MAJOR", "WRECK"), 30: ("WHO", "YOU")}


def read_words(path, wide=False):
    raw = Path(path).read_bytes()
    if wide:
        if hashlib.sha256(raw).hexdigest() != WIDE_HASH:
            raise ValueError("Expected wamerican 2020.12.07-2, file american-english")
        entries = raw.decode("utf8").splitlines()
    else:
        entries = raw.decode("utf8").lower().strip().splitlines()
        canonical = ("\n".join(entries)+"\n").encode("utf8")
        if hashlib.sha256(canonical).hexdigest() != words_hash:
            raise ValueError("Wrong original word list")
    return sorted({w.upper() for w in entries if w.isascii() and w.isalpha()})


def candidates(words, targets):
    """All hypotheses compete in exactly the same pool, including absent WRECK."""
    n = len(targets[0])
    pool = sorted(set(targets) | {w for w in words if len(w) == n and set(w) <= set(SHARED)})
    if not all(len(w) == n and set(w) <= set(SHARED) for w in pool):
        raise ValueError("Invalid candidate alphabet or length")
    return pool


def pair_summary(studies):
    """Count wins against a specified rival. Keep the two reproductions separate."""
    for (reference, mode), cases in studies.items():
        for copy in ("A", "B", "AB"):
            matrices = [m for c, m in cases if c in copy]
            for slot, words in TRIALS.items():
                for rival in words[1:]:
                    chosen = words[0]
                    tiles = [m[slot-1:slot-1+len(chosen)] for m in matrices]
                    deltas = np.array([score(t, chosen) - score(t, rival) for t in tiles])
                    margins = deltas.mean(1)
                    yield [reference, mode, copy, chosen, rival, len(tiles),
                           (margins > 0).sum(), (margins == 0).sum(),
                           *[round(float(v), 4) for v in
                             (margins.min(), margins.mean(), margins.max())]]


def ranks(words, studies):
    """Rank the mean matrix separately from counting how often a word ranks first."""
    # Use integer units for exact ties. First average full precision scores,
    # then round once per letter, as for the pooled period rankings in list.csv.
    modern = original()[0, 5:54]/200
    all_cases = {("original", "pooled"): [("AB", modern)], **studies}
    for slot, targets in TRIALS.items():
        pool = candidates(words, targets)
        ids = np.array([[ord(c)-65 for c in w] for w in pool])
        n = len(targets[0])
        for (source, mode), cases in all_cases.items():
            tiles = np.stack([m[slot-1:slot-1+n, :len(LETTERS)] for _, m in cases])
            tiles = np.concatenate([tiles.mean(0, keepdims=True), tiles])
            fixed = np.rint(tiles*10000).astype(np.int64)
            sums = sum(fixed[:, j, ids[:, j]] for j in range(n))
            maximum = sums.max(1, keepdims=True)
            unique = (sums == maximum).sum(1) == 1
            best = pool[sums[0].argmax()] if unique[0] else "TIE"
            for word in targets:
                val = sums[:, pool.index(word):pool.index(word)+1]
                rank = 1+(sums > val).sum(1)
                tied = (sums == val).sum(1)-1
                first = ((rank == 1) & unique)[1:]
                top_other = np.delete(sums[0], pool.index(word)).max()
                yield [source, mode, slot, word, len(pool), rank[0], tied[0], best,
                       round(float((val[0, 0]-top_other)/(n*10000)), 4),
                       len(first), first.sum(), rank[1:].min(), rank[1:].max()]
