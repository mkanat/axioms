"""Independently verify corpus matches from individual adjacent postings."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.prepare import ROOT
from ai.training.passages.run import Match
from ai.training.passages.scale.prepare import END, WORK, requests_for, sizes
from ai.training.passages.scale.run import Training

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.passages.scale.prepare import Request, Scale


def via_postings(data: Index, request: Request, steps: list[Scale]) -> list[Match]:
    """Recover each adjacent candidate once, respecting both ends of each row."""
    any_mass, query = request
    origins = data.encode(query)
    positions: set[int] = set()
    for cue, shift in [(origins[1], 1), (origins[2], -1)]:
        positions.update(pos + shift for pos in data.witnesses([cue], 1))
    matches = [Match() for _ in steps]
    for p in positions:
        code = data.text[p]
        w = data.words[code] if code else END
        if not any_mass and not w.isalpha():
            continue
        row = data.row(p)
        start, end = data.starts[row], data.starts[row + 1] - 1
        hit = [
            cue > 0 and start <= p + delta < end and data.text[p + delta] == cue
            for cue, delta in zip(origins, (-2, -1, 1, 2), strict=True)
        ]
        if not hit[1] and not hit[2]:
            continue
        for match, size in zip(matches, steps, strict=True):
            if p < size.stop:
                match.observe((sum(hit), hit[1] + hit[2]), w)
    return matches


def check(root: Path, split: str) -> None:
    """Sample all three tasks at each size, bounding the independent scan cost."""
    data = Index(root / "index")
    steps = sizes(root, data)
    requests = requests_for(root, split)
    train = Training(WORK / root.name / split, data, steps, requests)
    taken = {"blank": 0, "left": 0, "open": 0}
    for request in requests:
        any_mass, query = request
        arm = "open" if any_mass else "blank" if query[2] else "left"
        if taken[arm] >= 64:
            continue
        positions = sum(data.frequency(c) for c in data.encode(query[1:3]))
        if not 0 < positions <= 20_000:
            continue
        for i, match in enumerate(via_postings(data, request, steps)):
            if train.profile(i, request).match != match:
                raise ValueError(f"Disagree on {arm} at step {i} for {query}")
        taken[arm] += 1
    print(root.name, split, len(steps), "cutoffs verified", taken)
    if not min(taken.values()):
        raise ValueError("No requests checked for one or more arms")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    check(ROOT / args.corpus, args.split)
