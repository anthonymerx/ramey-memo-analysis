"""Measure the blur of the typing from its power spectrum. See BLUR-PLAN.md."""
import json
import sys

import numpy as np

import geometry_path
import geometry as geo
from implant import HERE, PITCH, STRIPS, Page, Shifted, contrast_at, field, memo_line
from measure import grids, spacing
from spacing import save

HX, HY = 19, 22                                     # window of 39 by 45 pixels
TAPER = np.outer(np.hanning(2*HY+3)[1:-1], np.hanning(2*HX+3)[1:-1])
FY, FX = np.meshgrid(np.fft.fftfreq(128), np.fft.fftfreq(128), indexing="ij")
RADIUS = np.hypot(FX, FY)
EDGES = np.arange(.02, .1001, .01)
SIGMAS = np.arange(2, 14.01, .5)


def rings(window):
    """Power in rings of spatial frequency, after removing the mean."""
    w = (window-window.mean())*TAPER
    p = np.abs(np.fft.fft2(w, (128, 128)))**2
    return np.array([p[(RADIUS >= a) & (RADIUS < b)].mean() for a, b in zip(EDGES, EDGES[1:])])


def cut(image, x, y):
    x, y = int(round(x)), int(round(y))
    return image[y-HY:y+HY+1, x-HX:x+HX+1]


def memo_windows():
    with np.load(HERE/"bands.npz", allow_pickle=False) as f:
        image = f["All-70B_all"].astype(float)
    track = geo.trace(image)
    p = geo.prof(image, track)
    name, grid = next(iter(grids(p)))
    x, rows = spacing(p, name, grid)
    pattern = next(r[5] for r in rows if r[:2] == [0, 1])
    slots = [i for i, c in enumerate(pattern) if c == "X" and i+1 not in (*range(9, 16), *range(24, 29))]
    return np.stack([rings(cut(image, x[i]-760, track[int(round(x[i]))-760])) for i in slots])


def page_windows(full):
    """Ring power of the marked cells of lines 2 to 8 in the right half. `full` is the scan in the frame of copy A."""
    data = json.loads((geometry_path.ROOT/"Replication"/"shape-inputs.json").read_text())
    out = []
    for k in range(7):
        u, v = np.array(data["lines"][k]).T
        for cell, x in enumerate(data["X"][k]):
            disputed = k == 0 and cell-4 in (*range(9, 16), *range(24, 29))
            if x+730 > 1650 and u[0]+24 < x < u[-1]-24 and data["density"][0][k][cell] > 18 and not disputed:
                out.append(rings(cut(full, x+730, np.interp(x, u, v)+190)))
    return np.stack(out)


def grain_windows(rng, n=400):
    with np.load(HERE/"paper.npz", allow_pickle=False) as f:
        strip = f["main"].astype(float)
    h, w = strip.shape
    return np.stack([rings(cut(strip, rng.integers(HX, w-HX), rng.integers(HY+8, h-HY-8))) for _ in range(n)])


def model(source, rng, letters=300):
    """Mean ring power of clean planted letters for every sigma. Neighbours overlap as on the page."""
    page = Page(source)
    names = [c for c in page.bank for _ in range(len(page.bank[c]))]       # letter frequencies of the source page
    text = [[page.bank[c][rng.integers(len(page.bank[c]))] for c in rng.choice(names, 5)] for _ in range(letters//5)]
    out = []
    for s in SIGMAS:
        total = []
        for word in text:
            f = -field(word, s, np.zeros((5, 2)))
            total += [rings(cut(f, 60+PITCH*(i+.5), f.shape[0]//2)) for i in range(5)]
        out.append(np.mean(total, 0))
    return np.array(out)


def fit(signal, error, models):
    w = 1/error**2
    scale = (models*signal*w).sum(1)/(models**2*w).sum(1)
    loss = (((scale[:, None]*models-signal)**2)*w).sum(1)
    return float(SIGMAS[loss.argmin()])


def estimate(lines, grain, models, rng, repeats=1000):
    pick = lambda a: a[rng.integers(len(a), size=len(a))].mean(0)
    draws = np.stack([pick(lines)-pick(grain) for _ in range(repeats)])
    error = draws.std(0)
    signal = lines.mean(0)-grain.mean(0)
    return {k: (fit(signal, error, m), *np.percentile([fit(d, error, m) for d in draws], [2.5, 97.5])) for k, m in models.items()}, signal, error


def check(models, rng, target, words):
    """Recover a known blur from letters planted in the real paper."""
    with np.load(HERE/"paper.npz", allow_pickle=False) as f:
        paper = Shifted(f["main"], STRIPS["main"])
    cy, x0, x1 = STRIPS["main"]
    rows = []
    for source in models:
        page = Page(source)
        names = [c for c in page.bank for _ in range(len(page.bank[c]))]
        for true in (5, 7.5, 10):
            got = []
            for _ in range(100):
                grain, lines = grain_windows(rng, 400), []
                for _ in range(words):
                    f = field([page.bank[c][rng.integers(len(page.bank[c]))] for c in rng.choice(names, 5)], true, rng.integers(-2, 3, size=(5, 2)))
                    centres = 60+PITCH*(np.arange(5)+.5)
                    f *= target/contrast_at(-f, centres).mean()
                    left = int(rng.integers(x0, x1-194))-60
                    image = paper[cy-58:cy+59, left:left+f.shape[1]]-f
                    lines += [rings(cut(image, c, 58)) for c in centres]
                lines = np.array(lines)
                error = np.sqrt(lines.var(0)/len(lines)+grain.var(0)/len(grain))
                got.append(fit(lines.mean(0)-grain.mean(0), error, models[source]))
            rows.append([source, true, float(np.median(got)), *np.percentile(got, [2.5, 97.5])])
    return rows


if __name__ == "__main__":
    stored = HERE/"blur-lines.csv"
    if len(sys.argv) > 1 and sys.argv[1].endswith(".npy"):      # the whole page, needed once
        power = page_windows(np.load(sys.argv[1]).astype(float))
        save(stored.name, " ".join(f"ring{i+1}" for i in range(8)), np.round(power, 1).tolist())
    lines = np.loadtxt(stored, delimiter=",", skiprows=1)
    rng = np.random.default_rng(19470711)
    models = {s: model(s, rng) for s in ("5", "29")}
    target, _ = memo_line()
    tests = check(models, rng, target, max(1, round(len(lines)/5)))
    for r in tests:
        print("check", *r)
    result, signal, error = estimate(lines, grain_windows(rng), models, rng)
    print("windows", len(lines), "signal over error by ring", np.round(signal/error, 1))
    for k, v in result.items():
        print("memo, letters of page", k, "sigma", v[0], "95%", v[1], v[2])
    if "--save" in sys.argv:
        save("blur.csv", "kind page true_sigma sigma low high", [["check", s, t, m, a, b] for s, t, m, a, b in tests]
             + [["memo", k, "", *v] for k, v in result.items()])
