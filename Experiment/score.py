"""Score blind answers against the sealed key.

    python3 Experiment/score.py --key out/key/answers.csv --answers reader1.csv --digest DIGEST

Answers have the columns sheet, line, status, answer. Status is read, blank, abstain or
missed. Use missed when the row could not be located. Every target needs one line.
"""
import argparse
import csv
import hashlib
from collections import defaultdict
from pathlib import Path

import numpy as np

STATUS = {"read", "blank", "abstain", "missed"}
KINDS = ("major", "wreck", "listed", "unlisted", "blank", "shuffled")


def load(path):
    with Path(path).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def join(key, answers):
    given = {}
    for r in answers:
        k = (r["sheet"], int(r["line"]))
        if k in given:
            raise ValueError(f"Two answers for {k}")
        if r["status"] not in STATUS:
            raise ValueError(f"Unknown status {r['status']!r} for {k}")
        if (r["status"] == "read") != bool(r["answer"].strip()):
            raise ValueError(f"Status and answer disagree for {k}")
        given[k] = (r["status"], r["answer"].strip().upper())
    wanted = {(r["sheet"], int(r["line"])) for r in key}
    if wanted != set(given):
        raise ValueError(f"{len(wanted - set(given))} targets unanswered, {len(set(given) - wanted)} unknown")
    return [(r["sheet"], r["kind"], r["answer"], *given[r["sheet"], int(r["line"])]) for r in key]


def by_sheet(rows, select, hit, draws=10_000, seed=1947):
    """Rate with a 95% interval from resampling whole sheets."""
    n, k = defaultdict(int), defaultdict(int)
    for r in rows:
        if select(r):
            n[r[0]] += 1
            k[r[0]] += bool(hit(r))
    sheets = sorted(n)
    if not sheets:
        return 0, 0, None, None, None
    N, K = np.array([n[s] for s in sheets]), np.array([k[s] for s in sheets])
    pick = np.random.default_rng(seed).integers(0, len(sheets), (draws, len(sheets)))
    rates = K[pick].sum(1) / N[pick].sum(1)
    lo, hi = np.quantile(rates, [.025, .975])
    if K.sum() in (0, N.sum()):
        # The bootstrap has no width here. Use the exact one-sided 97.5% bound, one unit per sheet.
        edge = 1 - .025 ** (1 / len(sheets))
        lo, hi = (0, edge) if K.sum() == 0 else (1 - edge, 1)
    return int(K.sum()), int(N.sum()), K.sum() / N.sum(), lo, hi


def report(rows):
    word = lambda r: r[1] in ("major", "wreck", "listed", "unlisted")
    right = lambda r: r[3] == "read" and r[4] == r[2]
    out = [("exact, all words", *by_sheet(rows, word, right))]
    out += [(f"exact, {k}", *by_sheet(rows, lambda r, k=k: r[1] == k, right)) for k in KINDS[:4]]
    for w in ("MAJOR", "WRECK"):
        out.append((f"false {w}, target is something else",
                    *by_sheet(rows, lambda r, w=w: r[2] != w, lambda r, w=w: r[4] == w)))
    out += [("exact among answered words", *by_sheet(rows, lambda r: word(r) and r[3] == "read", right)),
            ("abstained on a word", *by_sheet(rows, word, lambda r: r[3] == "abstain")),
            ("row missed", *by_sheet(rows, lambda r: True, lambda r: r[3] == "missed")),
            ("letters reported on a blank", *by_sheet(rows, lambda r: r[1] == "blank", lambda r: r[3] == "read")),
            ("exact, shuffled letters", *by_sheet(rows, lambda r: r[1] == "shuffled", right))]
    return out


def language_prior(rows, dictionary):
    """How often shuffled letters come back as a real word."""
    return by_sheet(rows, lambda r: r[1] == "shuffled", lambda r: r[3] == "read" and r[4] in dictionary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--key", type=Path, required=True)
    parser.add_argument("--answers", type=Path, required=True)
    parser.add_argument("--digest", required=True, help="digest published before the photographs were taken")
    a = parser.parse_args()
    if hashlib.sha256(a.key.read_bytes()).hexdigest() != a.digest:
        raise SystemExit("The key does not match the published digest")
    rows = join(load(a.key), load(a.answers))
    here = Path(__file__).resolve().parent
    known = set((here / "listed.txt").read_text().split()) | set((here / "unlisted.txt").read_text().split())
    print(f"{'measure':<42}{'count':>10}{'rate':>8}   95% interval, by sheet")
    for name, k, n, rate, lo, hi in report(rows) + [("shuffled letters read as a real word", *language_prior(rows, known))]:
        print(f"{name:<42}{k:>5}/{n:<4}" + ("" if rate is None else f"{rate:>8.2f}   {lo:.2f} to {hi:.2f}"))
