"""Learn relative positions from exact spelling of a Collection's first letters."""

from __future__ import annotations

import argparse
import subprocess
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.common import ARTICLES, DATA, compile_scan
from ai.training.alternates.terms import registry

if TYPE_CHECKING:
    from pathlib import Path

FOLDER = DATA / "layout"


class Layout(NamedTuple):
    """Order of the two forms, intervening width and neighbours of the second."""

    first: int
    gap: int
    before: int
    after: int
    equalities: int
    pages: int


def select(folder: Path = FOLDER) -> Layout:
    """Require one arrangement to recur in more different spellings than any other."""
    with (folder / "layouts").open(encoding="ascii") as f:
        observed = [Layout(*map(int, line.split())) for line in f]
    observed.sort(key=lambda r: r.equalities, reverse=True)
    if len(observed) < 2 or observed[0].equalities == observed[1].equalities:
        raise ValueError("No unique arrangement")
    return observed[0]


def observe(source: Path, root: Path, folder: Path) -> None:
    """Read only the training vocabulary, positions and page boundaries."""
    folder.mkdir(parents=True, exist_ok=True)
    forms = registry(root)
    ids = {t.text: i for i, t in enumerate(forms)}
    with (folder / "equal").open("w", encoding="ascii") as out:
        for x, term in enumerate(forms):
            words = term.text.split()
            if len(words) < 2:
                continue
            initials = "".join(w[0] for w in words)
            if initials in ids:
                print(x, ids[initials], file=out)
    subprocess.run(
        [compile_scan("layout/observe", root), source, root, folder], check=True
    )
    best = select(folder)
    with (root / "words").open(encoding="utf-8") as f:
        relevant = {best.before, best.after}
        names = {i: w.rstrip("\n") for i, w in enumerate(f) if i in relevant}
    print(best, names[best.before], names[best.after])


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    observe(ARTICLES, DATA, FOLDER)
