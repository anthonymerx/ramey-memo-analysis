"""Templates and the answer rule fixed in PROTOCOL.md. Row tracing is done by the caller."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Followup"))
from period import samples  # noqa: E402
from shapes import SETTINGS, project, unit  # noqa: E402

LETTERS = "ABCDEFGHIJKLMNOPRSTUVWY"       # present on both source pages
WORDS = (HERE / "listed.txt").read_text(encoding="ascii").split()


def templates_for(sheet_face):
    """Averages from the page that did not supply the sheet. setting x letter x site"""
    if sheet_face not in (5, 6):
        raise ValueError("Sheets are made from page 5 or page 6")
    ink, page, letter, _ = samples()
    source = page == (11 - sheet_face)
    mean = np.stack([ink[source & (letter == c)].mean(0) for c in LETTERS])
    return np.stack([unit(project(mean, s).reshape(len(LETTERS), -1)) for s in SETTINGS])


def answer(scores, marks, located, threshold):
    """scores: five slots x letters, averaged over settings. marks: slots above the cutoff.

    Returns (status, word, lead over the runner-up).
    """
    if not located:
        return "missed", "", 0.0
    if marks < 2:
        return "blank", "", 0.0
    ids = np.array([[LETTERS.index(c) for c in w] for w in WORDS])
    total = scores[np.arange(5), ids].mean(1)
    first, second = np.sort(total)[::-1][:2]
    lead = float(first - second)
    if lead <= 0 or lead < threshold:
        return "abstain", "", lead
    return "read", WORDS[int(total.argmax())], lead


def calibrate(leads, correct, limit=.05):
    """Smallest threshold with at most 5% wrong among answers given. None if there is none."""
    leads, correct = np.asarray(leads, float), np.asarray(correct, bool)
    for t in np.unique(leads):
        kept = leads >= t
        if (~correct[kept]).mean() <= limit:
            return float(t)
    return None
