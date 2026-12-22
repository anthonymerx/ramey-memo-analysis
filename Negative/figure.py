"""Draw positions 20 to 36 of line 2 in the three copies, with the measured contrast."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from copies import bands  # also makes Replication importable
import geometry as geo

HERE = Path(__file__).resolve().parent
INK, MUTED, MARK, GAP = "#191919", "#666666", "#257de0", "#c9c9c9"
data = bands()
fig, axes = plt.subplots(6, 1, figsize=(9, 7.4), dpi=170, height_ratios=[1.25, .8]*3)
for k, (name, title) in enumerate((("A", "Copy A, scan of a darkroom print"), ("B", "Copy B, from Randle (2022)"),
                                   ("All-70B", "2015 scan of the negative, All-70B"))):
    image = data[name]
    track = geo.trace(image)
    p = geo.prof(image, track)
    x = geo.grid(p)
    v, t, _ = geo.groups(x, p)
    start = int(np.abs(x-930).argmin())
    x, v = x[start:start+52], v[start:start+52]
    lo, hi = x[19]-20, x[35]+20
    a, b = int(lo)-760, int(hi)-760
    mid = int(track[a:b].mean())
    crop = image[mid-45:mid+45, a:b]
    top, bar = axes[2*k], axes[2*k+1]
    top.imshow(crop, cmap="gray", extent=(lo, hi, 0, 90), aspect="auto", vmin=np.percentile(crop, 1), vmax=np.percentile(crop, 99))
    top.set_title(title, loc="left", fontsize=10, color=INK)
    r = np.maximum(v[19:36]/t, 0)
    bar.bar(x[19:36], r, width=30, color=[MARK if q > 1 else GAP for q in r])
    bar.axhline(1, color=MUTED, lw=.8)
    bar.set_xlim(lo, hi), bar.set_ylim(0, 3)
    bar.set_yticks([0, 1, 2], ["0", "1", "2"], fontsize=8, color=MUTED)
    bar.set_xticks(x[19:36], range(20, 37) if k == 2 else [], fontsize=8, color=MUTED)
    top.set_xticks([]), top.set_yticks([])
    for s in (*top.spines.values(), *bar.spines.values()):
        s.set_visible(False)
    bar.axvspan(x[22]-19.4, x[32]+19.4, color="#257de0", alpha=.07, lw=0)
axes[5].set_xlabel("Position on line 2. Blue bars are marks, gray bars are gaps. Shaded: positions 23 to 33.", fontsize=9, color=INK)
axes[3].set_ylabel("Contrast / cutoff", fontsize=8, color=MUTED)
fig.tight_layout(h_pad=.4)
fig.savefig(HERE/"three-copies.png")
