"""Recompute the follow-up tables and compare to the release without modifying it."""
import argparse
import csv
import hashlib
import io
from pathlib import Path

import numpy as np

from measure import (HERE, ROOT, alternatives, five_letter_test, frames, hidden_checks, known_words,
                     list_checks, omissions, reference_counts, reversals)
from sensitivity import REPLACEMENTS, pair_summary, ranks, read_words
from shapes import LETTERS, WORDS, compare, controls, templates


def table(name, fields, rows, dest):
    stream = io.StringIO()
    out = csv.writer(stream, lineterminator="\n")
    fields = fields.split()
    out.writerow(fields)
    for row in rows:
        if len(row) != len(fields):
            raise ValueError(f"Unexpected number of fields in {name}")
        out.writerow(row)
    data = stream.getvalue().encode("ascii")
    if dest is not None:
        dest.mkdir(exist_ok=True, parents=True)
        (dest/name).write_bytes(data)
    elif (HERE/name).read_bytes() != data:
        raise ValueError(f"Mismatch in {name}. Use --output DIR to inspect.")
    print(name, len(data.splitlines())-1, "rows")


def verify(folder, manifest):
    for line in (folder/manifest).read_text().splitlines():
        digest, filename = line.split("  ", 1)
        if hashlib.sha256((folder/filename).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Input digest mismatch: {filename}")


def run(dest=None, words=None, wide=None):
    if dest is not None and dest.resolve() in (HERE, ROOT):
        raise ValueError("Choose a separate output directory")
    standard = read_words(words) if words else None
    expanded = read_words(wide, wide=True) if wide else None
    verify(ROOT, "SHA256SUMS.txt")
    if dest is None:
        verify(HERE, "SHA256SUMS.txt")
    models = templates()
    checks, detail, pairs, known = controls(models)
    prefix = "sigma jitter noise "
    table("controls.csv", prefix+"letters correct words exact C C_pair_correct M M_pair_correct",
          checks, dest)
    extra, predictions, _, known_extra = controls(models, "29")
    table("control29.csv", prefix+"letters correct words exact C C_pair_correct M M_pair_correct",
          extra, dest)
    neighbor_rows = []
    for page, suffix in ((5, ""), (29, "29")):
        totals, _, _, _ = controls(models, suffix, neighbors=True)
        neighbor_rows.extend([[page, *r] for r in totals])
    table("neighbors.csv", "page "+prefix+"letters correct words exact C C_pair_correct M M_pair_correct",
          neighbor_rows, dest)
    table("predictions29.csv", prefix+"sample group label predicted C_minus_M", predictions, dest)
    table("predictions.csv", prefix+"sample group label predicted C_minus_M", detail, dest)
    table("recombined.csv", prefix+"source draws full_V full_R full_ties omit_V omit_R omit_ties flips",
          pairs, dest)
    table("alternatives.csv", "line cell word score top ranks", alternatives(), dest)
    table("competition.csv", "cell word score alternatives higher equal", reference_counts(), dest)
    table("hidden.csv", "copy left right method pitch cutoff max_y_change default_span matches settings",
          hidden_checks(), dest)
    spaces, scores, points = [], [], []
    banks = {name: templates(*replace) for name, replace in REPLACEMENTS.items()}
    studies = {}
    by_mode = {"period_raw": [], "period_centered": []}
    for copy, image, name, track, x, rows in frames():
        if rows:
            spaces.extend([[copy, name, *r] for r in rows])
            pattern = next(r[5] for r in rows if r[:2] == [0, 1])
            if name == "global":
                global_pattern = pattern
        else:
            pattern = global_pattern[:len(x)]
        # Exclude both tested stretches from the centering baseline.
        mask = np.array([letter == "X" for letter in pattern])
        mask[8:15] = False
        mask[22:33] = False
        for i, center in enumerate(x):
            points.append([copy, name, i+1, round(float(center), 4),
                           round(float(track[round(center)-760]+220), 4), int(mask[i])])
        for bank, model in banks.items():
            for row, matrix in compare(image, track, x, mask, model):
                studies.setdefault((bank, row[1]), []).append((copy, matrix[:49]))
                if bank == "Dallas":
                    by_mode["period_"+row[1]].append(matrix[:49])
                    scores.append([copy, name, *row])
    table("geometry.csv", "copy grid slot x y baseline", points, dest)
    table("spacing.csv", "copy grid shift scale cutoff span first_word all_slots "
          + " ".join(f"ratio{i}" for i in range(23, 34)), spaces, dest)
    table("period.csv", "copy grid shear mode width height sigma top full_delta omit3_delta "
          + "d1 d2 d3 d4 d5 d6 d7 " + " ".join(w for ws in WORDS.values() for w in ws),
          scores, dest)
    table("word-omissions.csv", "model cell preferred comparison omitted margin",
          omissions(by_mode), dest)
    table("reference-pairs.csv", "templates mode copy word rival settings wins ties minimum mean maximum",
          pair_summary(studies), dest)
    rank_fields = ("templates mode slot word pool pooled_rank tied best margin "
                   "settings first_alone best_rank worst_rank")
    if expanded:
        table("wide-ranks.csv", rank_fields, ranks(expanded, studies), dest)
    else:
        print("Supply --wide to recompute wide-ranks.csv.")
    if standard:
        table("common-ranks.csv", rank_fields, ranks(standard, studies), dest)
        table("known-words29.csv", prefix+"group length listed alternatives higher equal top_correct",
              known_words(words, known_extra, LETTERS), dest)
        table("reversals.csv", "omitted pairs full_ties omit_ties reversals both_margins",
              reversals(words), dest)
        table("known-words.csv", prefix+"group length listed alternatives higher equal top_correct",
              known_words(words, known, LETTERS), dest)
        table("five-letter.csv", prefix+"source pool draws correct first_major first_wreck top_ties "
              "pair_major pair_wreck pair_ties", five_letter_test(words, known), dest)
        pooled = {k: np.rint(np.mean(v, axis=0)*10000).astype(np.int64)
                  for k, v in by_mode.items()}
        table("list.csv", "model cell word alternatives higher equal best_alternative",
              list_checks(words, pooled, LETTERS), dest)
    else:
        print("Supply --words to recompute the six original-list tables.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write fresh tables to this directory")
    parser.add_argument("--words", type=Path, help="Kaufman list, checked against original digest")
    parser.add_argument("--wide", type=Path, help="wamerican 2020.12.07-2, file american-english")
    args = parser.parse_args()
    run(args.output, args.words, args.wide)
