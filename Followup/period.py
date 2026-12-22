"""Check the original PBM rasters and, optionally, the samples from pages 29 and 52."""
import csv
import hashlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PBM = {
    5: ("raw-000.pbm", "4f17516eac856c859f8779e7e43bf76db9dd19371f8c8a10994fe5e34199f5fa"),
    6: ("raw-005.pbm", "d3b0be5862d9c77b3ba0c42e29fdd8c2853a28469f3cb94d6329be45cd378fec"),
    29: ("extra-000.pbm", "7b6bd8cc7be7f6c4ce64659fe1d444760fc705946b112aaa0345d7cf136fde79"),
    52: ("p52-000.pbm", "01cb7a2171be1876fcd24d7c0dcc55afa414c0585e8d9abd7b9d84c58f3a2b01"),
}


def labels(suffix=""):
    with (HERE / f"labels{suffix}.csv").open(encoding="ascii") as f:
        return list(csv.DictReader(f))


def read_pbm(directory, page):
    name, digest = PBM[page]
    data = (directory / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected source raster: {name}")
    magic, size, payload = data.split(b"\n", 2)
    width, height = map(int, size.split())
    if magic != b"P4":
        raise ValueError("Expected a raw binary PBM")
    bits = np.frombuffer(payload, dtype="u1").reshape(height, -1)
    return np.unpackbits(bits, axis=1)[:, :width]


def extract(directory, suffix=""):
    rows = labels(suffix)
    pages = {p: read_pbm(directory, p) for p in {int(r["page"]) for r in rows}}
    patches = []
    for row in rows:
        p, x, y = map(int, (row["page"], row["x"], row["y"]))
        patches.append(pages[p][y-11:y+12, x-9:x+10])
    return np.stack(patches)


def samples(suffix=""):
    with np.load(HERE / f"samples{suffix}.npz", allow_pickle=False) as data:
        tiles = data["ink"]
    meta = labels(suffix)
    if tiles.shape != (len(meta), 23, 19) or not np.isin(tiles, [0, 1]).all():
        raise ValueError("Invalid samples")
    page = np.array([int(r["page"]) for r in meta])
    letter = np.array([r["label"] for r in meta])
    group = np.array([int(r["group"]) for r in meta])
    return tiles, page, letter, group


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="directory with raw-000.pbm and raw-005.pbm")
    parser.add_argument("--extra", action="store_true", help="also verify extra-000.pbm and p52-000.pbm, pages 29 and 52")
    parser.add_argument("--output", type=Path, help="write new arrays in a separate directory")
    args = parser.parse_args()
    for tag in (("", "29", "52") if args.extra else ("",)):
        measured = extract(args.directory, tag)
        if args.output:
            args.output.mkdir(exist_ok=True, parents=True)
            with (args.output/f"samples{tag}.npz").open("xb") as f:
                np.savez_compressed(f, ink=measured)
        else:
            np.testing.assert_array_equal(measured, samples(tag)[0])
            print(f"All {len(measured)} letter samples match the source for samples{tag}.npz.")
