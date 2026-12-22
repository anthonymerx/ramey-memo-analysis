"""Run the frozen spacing test on the 2015 scans of the negative. See PROTOCOL.md.

Usage: python spacing.py DIRECTORY   (the TIFF files, named All-70B.tif and so on)
"""
import csv
import hashlib
import itertools
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "Replication"), str(HERE.parent / "Followup")]
import geometry as geo
from measure import OUTSIDE, hidden_fits, spacing

PATTERN = "-XXXXX-XXX-"
DISPUTED = (1750, 2200, 270, 470)


def picture(path):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    return np.asarray(Image.open(path).convert("L"), dtype=np.float32)


def box(a, r):
    """Mean over a square of side 2r+1."""
    return geo.smooth(geo.smooth(a, r).T, r).T


def bandpass(a, r):
    return box(a, r) - box(a, 18)


def design(x, y, order):
    q = [np.ones_like(x, dtype=float), x, y]
    if order > 1:
        q += [x*x, x*y, y*y]
    return np.stack(q, -1)


def sample(image, u, v):
    """Bilinear, u is the row and v the column. Outside the frame gives NaN."""
    h, w = image.shape
    ok = (u >= 0) & (v >= 0) & (u <= h-2) & (v <= w-2)
    u, v = np.where(ok, u, 0), np.where(ok, v, 0)
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = u-i, v-j
    z = ((1-a)*(1-b)*image[i, j] + (1-a)*b*image[i, j+1] + a*(1-b)*image[i+1, j] + a*b*image[i+1, j+1])
    return np.where(ok, z, np.nan)


def reduce(a, s):
    return a[:a.shape[0]//s*s, :a.shape[1]//s*s].reshape(a.shape[0]//s, s, -1, s).mean((1, 3))


def match(a, b, ratio, tilt, shape, fixed):
    """Best normalized correlation of a with b resampled at this ratio and tilt."""
    h, w = int(b.shape[0]/ratio), int(b.shape[1]/ratio)
    y, x = np.mgrid[:h, :w]
    yy, xx = y-h/2, x-w/2
    u = (np.cos(tilt)*yy + np.sin(tilt)*xx)*ratio + b.shape[0]/2
    v = (-np.sin(tilt)*yy + np.cos(tilt)*xx)*ratio + b.shape[1]/2
    c = sample(b, u, v)
    hole = np.isnan(c)
    c = np.where(hole, np.nanmean(c), c)
    c = c - box(c, 6)
    c[hole] = 0
    fa, fa2, f1 = fixed
    F = lambda z: np.conj(np.fft.rfft2(z, shape))
    back = lambda z: np.fft.irfft2(z, shape)
    one = F(np.ones_like(c))
    n = back(f1*one)
    q = back(fa*F(c))/np.sqrt(np.maximum(back(fa2*one)*back(f1*F(c*c)), 1e-6*(a*a).sum()*(c*c).sum()))
    q[n < .5*min(a.size, c.size)] = -1
    k = q.argmax()
    dy, dx = np.unravel_index(k, q.shape)
    return float(q.flat[k]), int(dy-shape[0]*(dy >= a.shape[0])), int(dx-shape[1]*(dx >= a.shape[1])), h, w


def coarse(ref, scan):
    """Find the page: quarter turns, reflection, scale from 1.5 to 8, tilt up to 6 degrees."""
    best = None
    for f, s in ((16, 32), (8, 16)):
        a, b0 = reduce(ref, f), reduce(scan, s)
        a = a - box(a, 6)
        if best is None:
            tries = list(itertools.product((0, 1), range(4), np.geomspace(1.5, 8, 48), np.radians(np.arange(-6, 6.1, 2))))
        else:
            tries = list(itertools.product((best[1],), (best[2],), best[3]*np.linspace(.96, 1.04, 9),
                                           best[4]+np.radians(np.linspace(-1.5, 1.5, 7))))
        top = (-1,)
        for flip, turn, scale, tilt in tries:
            b = orient(b0, flip, turn)
            ratio = scale*f/s
            size = [int(a.shape[i]+b.shape[i]/ratio)+1 for i in (0, 1)]
            shape = [next(k for k in range(z, 2*z+16) if k % 16 == 0 and max_prime(k) <= 5) for z in size]
            fixed = [np.fft.rfft2(z, shape) for z in (a, a*a, np.ones_like(a))]
            r, *rest = match(a, b, ratio, tilt, shape, fixed)
            if r > top[0]:
                top = (r, flip, turn, float(scale), float(tilt), *rest, f, s, b.shape)
        best = top
    return best


def max_prime(k):
    for p in (2, 3, 5):
        while k % p == 0:
            k //= p
    return k if k > 1 else 5


def orient(scan, flip, turn):
    return np.rot90(scan[:, ::-1] if flip else scan, turn)


def first_map(best):
    """Affine map from copy A (x, y) to the row and column of the turned scan."""
    _, _, _, scale, tilt, dy, dx, h, w, f, s, (H, W) = best
    ratio = scale*f/s
    pts = np.array([(x, y) for x in (0, 1500, 2900) for y in (0, 480, 960)], float)
    yy, xx = pts[:, 1]/f - dy - h/2, pts[:, 0]/f - dx - w/2
    u = ((np.cos(tilt)*yy + np.sin(tilt)*xx)*ratio + H/2)*s
    v = ((-np.sin(tilt)*yy + np.cos(tilt)*xx)*ratio + W/2)*s
    return np.linalg.lstsq(design(*pts.T, 1), np.stack([u, v], 1), rcond=None)[0]


def refine(ref, scan, A, r, rad, step, L, order, strict):
    """One pass of register.py. The scan is resampled to the frame of copy A first."""
    M = lambda x, y: design(x, y, 1 if len(A) == 3 else 2) @ A
    Y, X = np.mgrid[:ref.shape[0], :ref.shape[1]].astype(float)
    uv = M(X, Y)
    moved = sample(scan, uv[..., 0], uv[..., 1])
    hole = np.isnan(moved)
    moved = np.where(hole, np.nanmean(moved), moved)
    d0, d1 = bandpass(ref, r), bandpass(moved, r)
    rows = []
    for cx, cy in itertools.product(range(860, 2890, 140), range(305, 860, 110)):
        x0, x1, y0, y1 = DISPUTED
        if strict and cx+L > x0 and cx-L < x1 and cy+L > y0 and cy-L < y1:
            continue
        gy, gx = np.mgrid[-L:L:step, -L:L:step]
        gx, gy = gx.ravel()+cx, gy.ravel()+cy
        if gx.max()+rad >= ref.shape[1] or gy.max()+rad >= ref.shape[0] or hole[cy, cx]:
            continue
        e = d0[gy, gx]
        e = e-e.mean()
        off = np.arange(-rad, rad+1, step)
        xx, yy = (q.ravel() for q in np.meshgrid(off, off))
        j = d1[gy+yy[:, None], gx+xx[:, None]]
        j = j-j.mean(1, keepdims=True)
        s = j@e/np.sqrt((j*j).sum(1)*(e@e))
        k = s.argmax()
        rows.append([cx, cy, xx[k], yy[k], s[k]])
    C = np.array(rows, float)
    target = M(C[:, 0]+C[:, 2], C[:, 1]+C[:, 3])
    D = design(C[:, 0], C[:, 1], order)
    B = np.linalg.lstsq(D, target, rcond=None)[0]
    size = np.sqrt(abs(np.linalg.det(A[1:3])))
    for _ in range(5):
        res = np.linalg.norm(D@B-target, axis=1)/size
        good = (res < max(2, 2*np.median(res))) & (C[:, 4] > .17)
        B = np.linalg.lstsq(D[good], target[good], rcond=None)[0]
    res = np.linalg.norm(D@B-target, axis=1)/size
    return B, int(good.sum()), len(C), float(np.median(res[good])), float(np.median(C[good, 4]))


def register(ref, scan, strict, best=None):
    best = best or coarse(ref, scan)
    turned = orient(scan, best[1], best[2])
    A = first_map(best)
    size = np.sqrt(abs(np.linalg.det(A[1:3])))
    turned = box(turned, max(0, int(round((size-1)/2))))
    for args in ((4, 28, 4, 84, 1), (3, 10, 2, 76, 2), (2, 5, 1, 63, 2)):
        A, n, tried, res, cor = refine(ref, turned, A, *args, strict)
    return turned, A, best, n, tried, res, cor


def band(turned, A):
    y, x = np.mgrid[220:470, 760:2976].astype(float)
    uv = design(x, y, 2) @ A
    return sample(turned, uv[..., 0], uv[..., 1])


def settings(image):
    """The 81 settings of study_check.verify_spacing."""
    rows = []
    for f in (.5, 1., 2.):
        track = geo.trace(image, f)
        for r, d in itertools.product([9, 12, 15], [26, 29, 32]):
            p = geo.prof(image, track, r, d)
            x = geo.grid(p)
            start = int(np.abs(x-930).argmin())
            for w in (9, 12, 15):
                _, t, bits = geo.groups(x, p, w)
                rows.append([f, 2*r+1, d, 2*w+1, round(float(x[1]-x[0]), 3), round(float(t), 4), bits[start:start+52]])
    return rows


def hidden(image):
    for bounds in ((1750, 2200), OUTSIDE):
        for method, track, grid, cut in hidden_fits(image, bounds):
            _, rows = spacing(geo.prof(image, track), "hidden", grid, cut)
            yield [*bounds, method, next(r[3] for r in rows if r[:2] == [0, 1]),
                   sum(r[3] == PATTERN for r in rows), len(rows)]


def save(name, fields, rows):
    with (HERE/name).open("w", newline="", encoding="ascii") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(rows)


def main(folder, names):
    ref = picture(HERE.parent/"Replication"/"original"/"memo.jpg")
    summary, detail, strip, bands = [], [], [], {}
    for name in names:
        path = Path(folder)/f"{name}.tif"
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        scan = picture(path)
        page = coarse(ref, scan)
        for mode in ("all", "strict"):
            turned, A, best, n, tried, res, cor = register(ref, scan, mode == "strict", page)
            image = band(turned, A)
            covered = float(np.isfinite(image).mean())
            head = [name, mode, digest[:16], round(best[0], 3), n, tried, round(res, 2), round(cor, 3), round(covered, 3)]
            if covered < 1 or n < 25 or res > 4:
                summary.append(head+["no result", "", "", "", ""])
                print(summary[-1], best, flush=True)
                continue
            bands[f"{name}_{mode}"] = np.rint(image).astype("u1")
            image = bands[f"{name}_{mode}"].astype(float)
            rows = settings(image)
            detail += [[name, mode, *r] for r in rows]
            strip += [[name, mode, *r] for r in hidden(image)]
            span = [r[-1][22:33] for r in rows]
            default = next(r for r in rows if r[:4] == [1., 25, 29, 25])
            summary.append(head+[sum(s == PATTERN for s in span), sum(s[6] == "-" for s in span),
                                 len(span), default[4], default[-1]])
            print(summary[-1], best, flush=True)
    return summary, detail, strip, bands


if __name__ == "__main__":
    names = sys.argv[2].split(",") if len(sys.argv) > 2 else ["All-70B"]
    summary, detail, strip, bands = main(sys.argv[1], names)
    if "--save" in sys.argv:
        save("summary.csv", "file registration sha256_16 coarse_r patches tried residual patch_r covered pattern_23_33 gap_29 settings pitch positions_1_to_52", summary)
        save("settings.csv", "file registration smoothness height offset width pitch threshold positions_1_to_52", detail)
        save("hidden.csv", "file registration left right method default_span matches settings", strip)
        np.savez_compressed(HERE/"bands.npz", **bands)
    else:
        for r in strip:
            print(r)
