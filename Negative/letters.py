"""Run the follow-up's letter comparison on the scan of the negative. See ADDED.md.

Usage: python letters.py WORDS WIDE [--save]   (the two dictionaries named in Followup/README.md)
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "Replication"), str(HERE.parent / "Followup")]
import geometry as geo
from measure import ROOT, frames, grids, spacing
from sensitivity import REPLACEMENTS, ranks, read_words
from shapes import compare, templates
from spacing import save


def negative(name="All-70B_all"):
    """The same four grids as measure.frames(), on the band from the negative."""
    with np.load(HERE/"bands.npz", allow_pickle=False) as f:
        image = f[name].astype(float)
    track = geo.trace(image)
    p = geo.prof(image, track)
    for grid_name, grid in grids(p):
        x, rows = spacing(p, grid_name, grid)
        yield "N", image, grid_name, track, x, rows
    legacy = json.loads((ROOT/"shape-inputs.json").read_text())
    x = np.array(legacy["X"][0][5:54])+730
    u, v = np.array(legacy["lines"][0]).T
    yield "N", image, "hand", np.interp(np.arange(image.shape[1])+30, u, v)-30, x, []


def studies(cases):
    banks = {name: templates(*replace) for name, replace in REPLACEMENTS.items()}
    out = {}
    for copy, image, name, track, x, rows in cases:
        if rows:
            pattern = next(r[5] for r in rows if r[:2] == [0, 1])
            if name == "global":
                overall = pattern
        else:
            pattern = overall[:len(x)]
        mask = np.array([c == "X" for c in pattern])
        mask[8:15] = False
        mask[22:33] = False
        for bank, model in banks.items():
            for row, matrix in compare(image, track, x, mask, model):
                out.setdefault(copy, {}).setdefault((bank, row[1]), []).append((copy, matrix[:49]))
    return out


def main(words, wide):
    data = studies([*frames(), *negative()])
    for label, pool in (("common", read_words(words)), ("wide", read_words(wide, wide=True))):
        for copy, cases in data.items():
            for row in ranks(pool, cases):
                if row[0] != "original":
                    yield [label, copy, *row]


if __name__ == "__main__":
    rows = list(main(sys.argv[1], sys.argv[2]))
    fields = ("list copy templates mode slot word pool pooled_rank tied best margin "
              "settings first_alone best_rank worst_rank")
    if "--save" in sys.argv:
        save("ranks.csv", fields, rows)
    for r in rows:
        if r[2] == "Dallas":
            print(*r)
