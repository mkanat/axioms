"""Form matched comparisons on forecasts from training text alone."""

from __future__ import annotations

import argparse
import random
import subprocess
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.common import ARTICLES, DATA, compile_scan
from ai.training.alternates.nominate import forecasts
from ai.training.alternates.terms import registry

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.alternates.terms import Term

type Band = tuple[int, bool, int]


def band(term: Term) -> Band:
    """Match word count, capitalization and power-of-two exposure bands."""
    return len(term.text.split()), term.text[0].isupper(), term.pages.bit_length()


class Offer(NamedTuple):
    """Choose donors before training-followers and verification evidence are read."""

    anchor: int
    aligned: int
    loose: int
    strength: int


class Item(NamedTuple):
    """Keep swaps and missing controls explicit."""

    anchor: int
    donor: int
    other: int
    rival: int
    loose: int
    strength: int


def groups(folder: Path) -> list[Item]:
    """Shuffle the forecast indices only. Discard the final odd index in each band."""
    forms = registry(folder)
    bands: dict[tuple[Band, Band], list[Offer]] = defaultdict(list)
    for s in forecasts("near", folder):
        a = s.choices["aligned"]
        if s.level and a.partner >= 0:
            q = Offer(s.unit, a.partner, s.choices["loose"].partner, a.score)
            bands[(band(forms[q.anchor]), band(forms[q.aligned]))].append(q)
    rows = []
    rng = random.Random(0)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - Reproducible experimental assignment.
    for block in bands.values():
        rng.shuffle(block)
        for j in range(1, len(block), 2):
            u, v = block[j - 1], block[j]
            if len({u.anchor, v.anchor, u.aligned, v.aligned}) < 4:
                continue
            for a, b in ((u, v), (v, u)):
                rows.append(
                    Item(a.anchor, a.aligned, b.anchor, b.aligned, a.loose, a.strength)
                )
    return rows


def propose(source: Path, folder: Path) -> None:
    """Save the unlabelled assignment and write unseen continuations."""
    rows = groups(folder)
    questions = {
        (r.anchor, v) for r in rows for v in (r.donor, r.rival, r.loose) if v >= 0
    }
    with (folder / "assignment").open("w", encoding="ascii") as f:
        for item in rows:
            print(*item, file=f)
    with (folder / "donors").open("w", encoding="ascii") as f:
        for u, v in sorted(questions):
            print(u, v, file=f)
    print(len(rows), "recipients and", len(questions), "donor requests", flush=True)
    subprocess.run(
        [compile_scan("placement/write", folder), source, folder], check=True
    )


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    propose(ARTICLES, DATA)
