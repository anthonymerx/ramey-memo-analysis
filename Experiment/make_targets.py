"""Build printable test sheets from the 1947 letter samples and seal the answer key.

    python3 Experiment/make_targets.py --seed SECRET --sheets out/sheets --key out/key

Give the sheets to whoever folds and photographs them. Give the key folder to someone
else. The readers get neither. Publish only the digest printed at the end.
"""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Followup"))
from period import samples  # noqa: E402

PITCH, LINE, MARGIN = 20, 68, 60          # pixels at 200 dpi, as on the source pages
SLOTS, ROWS = 52, 14
FIRST = 24                                # one-based slot of the five-letter target
# Kinds of target per sheet. Every sheet has one MAJOR and one WRECK.
KINDS = ("major", "wreck", "listed", "listed", "listed", "listed", "unlisted", "unlisted",
         "unlisted", "blank", "shuffled", "shuffled")
FILLER = ("THE", "AND", "FOR", "AT", "OF", "ON", "IN", "TO", "REPORT", "OFFICE", "TODAY", "NIGHT", "FIELD",
          "LETTER", "GENERAL", "NOTICE", "SECOND", "THIRD", "WILL", "BE", "SENT", "UNDER", "COVER", "LATER")


def words(name):
    return [w for w in (HERE / name).read_text(encoding="ascii").split() if w]


def filler(rng, n):
    """Ordinary words that fill exactly n slots, the last one blank."""
    for _ in range(10_000):
        out = []
        while len(" ".join(out)) < n - 1:
            out.append(str(rng.choice(FILLER)))
        line = " ".join(out)
        if len(line) == n - 1:
            return line + " "
    raise ValueError("No filler of that length")


def compose(rng, kind, pools):
    if kind == "blank":
        return " " * 5
    if kind == "shuffled":
        # Letters of a listed word in an order that spells no listed word.
        while True:
            w = "".join(rng.permutation(list(str(rng.choice(pools["listed"])))))
            if w not in pools["all"]:
                return w
    if kind in ("major", "wreck"):
        return kind.upper()
    return str(rng.choice(pools[kind]))


def sheet_text(rng, pools):
    kinds = list(rng.permutation(KINDS))
    rows = [filler(rng, SLOTS + 1)[:SLOTS]]
    for kind in kinds:
        target = compose(rng, kind, pools)
        rows.append(filler(rng, FIRST - 1) + target + " " + filler(rng, SLOTS - FIRST - 4))
    rows.append(filler(rng, SLOTS + 1)[:SLOTS])
    return kinds, rows


def render(rng, rows, face):
    ink, page, letter, _ = samples()
    bank = {c: np.flatnonzero((page == face) & (letter == c)) for c in set(letter)}
    img = np.zeros((2 * MARGIN + LINE * ROWS, 2 * MARGIN + PITCH * SLOTS), "u1")
    for r, text in enumerate(rows):
        for c, ch in enumerate(text):
            if ch == " ":
                continue
            options = bank.get(ch, [])
            if not len(options):
                raise ValueError(f"Page {face} has no {ch}")
            y, x = MARGIN + r * LINE + LINE // 2, MARGIN + c * PITCH + PITCH // 2
            img[y-11:y+12, x-9:x+10] |= ink[rng.choice(options)]
    return img


def save_pgm(path, img):
    path.write_bytes(b"P5\n%d %d\n255\n" % img.shape[::-1] + (255 * (1 - img)).astype("u1").tobytes())


def main(seed, sheets, key, count):
    rng = np.random.default_rng(int.from_bytes(hashlib.sha256(seed.encode()).digest()[:8], "big"))
    listed, unlisted = words("listed.txt"), words("unlisted.txt")
    pools = {"listed": [w for w in listed if w not in ("MAJOR", "WRECK")], "unlisted": unlisted,
             "all": set(listed) | set(unlisted)}
    sheets.mkdir(parents=True)
    key.mkdir(parents=True)
    codes = [f"{n:03d}" for n in rng.choice(np.arange(100, 1000), count, replace=False)]
    answers = []
    for i, code in enumerate(codes):
        face = (5, 6)[i % 2]               # New Orleans or Dallas samples, never mixed on a sheet
        kinds, rows = sheet_text(rng, pools)
        save_pgm(sheets / f"sheet-{code}.pgm", render(rng, rows, face))
        for line, (kind, text) in enumerate(zip(kinds, rows[1:-1]), 2):
            answers.append([code, line, face, kind, text[FIRST-1:FIRST+4].strip()])
        (key / f"text-{code}.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="ascii")
    with (key / "answers.csv").open("w", newline="", encoding="ascii") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("sheet line face kind answer".split())
        w.writerows(sorted(answers))
    return hashlib.sha256((key / "answers.csv").read_bytes()).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--seed", required=True, help="secret phrase, kept with the key")
    parser.add_argument("--sheets", type=Path, required=True)
    parser.add_argument("--key", type=Path, required=True)
    parser.add_argument("--count", type=int, default=30)
    a = parser.parse_args()
    if a.sheets.resolve() == a.key.resolve():
        raise SystemExit("Keep the key in a different folder")
    print("Publish this digest of the answer key:", main(a.seed, a.sheets, a.key, a.count))
