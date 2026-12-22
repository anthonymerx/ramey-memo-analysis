"""How alike are the copies at the scale of film grain? Uses the stored bands only."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Replication"))
from spacing import box, save

NAMES = ("A", "B", "All-55B", "All-70B", "All-95B")


def bands():
    with np.load(HERE.parent/"Replication"/"row-inputs.npz", allow_pickle=False) as f:
        a, b = f["luminance"].astype(float)
    with np.load(HERE/"bands.npz", allow_pickle=False) as f:
        return {"A": a, "B": b, **{n: f[n+"_all"].astype(float) for n in NAMES[2:]}}


def alike(a, b, reach=6):
    """Median over tiles of the best correlation within a few pixels of shift."""
    a, b = (box(z, 1)-box(z, 4) for z in (a, b))
    unit = lambda z: (z-z.mean())/np.linalg.norm(z-z.mean())
    steps = range(-reach, reach+1)
    return float(np.median([max((unit(a[30:220, x:x+200])*unit(b[30+dy:220+dy, x+dx:x+200+dx])).sum()
                                for dy in steps for dx in steps) for x in range(40, 2000, 200)]))


def table():
    data = bands()
    return [[p, q, round(alike(data[p], data[q]), 3)] for i, p in enumerate(NAMES) for q in NAMES[i+1:]]


if __name__ == "__main__":
    rows = table()
    if "--save" in sys.argv:
        save("copies.csv", "first second correlation", rows)
    for r in rows:
        print(*r)
