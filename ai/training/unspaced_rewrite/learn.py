"""Find exchanges after discarding spaces and inferring new boundaries."""

from __future__ import annotations

import argparse
import hashlib
import sys
from collections import Counter
from itertools import accumulate, pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import ROOT
from ai.training.rephrase.exchanges import (
    END,
    START,
    WIDTH,
    Exchange,
    compare,
    discover,
)
from ai.training.rephrase.run import capitals

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.rephrase.exchanges import Pair, Words

WORK = ROOT / "unspaced_rewrite"
BASE = ROOT / "unspaced" / "tatoeba"
DATA = ROOT / "tatoeba"
WIDTHS = {"three": 3, "four": 4, "five": 5}
CUTS = ("inferred", "given", "again", "mirror", *WIDTHS)
PARTS = ("full", "outside", "matched")


class Source(NamedTuple):
    """Hold train and inference cuts fixed for a complete run."""

    cuts: str
    part: str

    def folder(self) -> Path:
        """Keep alternative evidence separate from the original corpus."""
        return WORK / self.part / self.cuts

    def path(self, panel: str) -> Path:
        """Refer to original cuts only for a supplied-space control."""
        if self.cuts == "again":
            return self.folder() / f"{panel}.txt"
        folder = BASE if self.part == "full" else WORK / self.part / "projected"
        ext = "orig" if self.cuts == "given" else "txt"
        return folder / f"{panel}.{ext}"

    def lines(self, panel: str) -> Iterator[str]:
        """Apply the same rule to each training and evaluation row."""
        with self.path(panel).open(encoding="ascii") as stream:
            for raw in stream:
                yield recut(raw, self.cuts)

    def rows(self, panel: str) -> Iterator[Words]:
        """Pool case when matching spans."""
        for line in self.lines(panel):
            yield tuple(map(sys.intern, line.lower().split()))


def recut(line: str, method: str) -> str:
    """Keep all letters and their order, changing only internal boundaries."""
    if method in {"inferred", "given", "again"}:
        return line.rstrip("\n")
    units = line.split()
    letters = "".join(units)
    if method == "mirror":
        positions = accumulate(map(len, reversed(units)), initial=0)
        return " ".join(letters[a:b] for a, b in pairwise(positions))
    if method in WIDTHS:
        n = WIDTHS[method]
        return " ".join(letters[i : i + n] for i in range(0, len(letters), n))
    raise ValueError(method)


def counts(rows: Iterable[Words]) -> Counter[Pair]:
    """Keep changes in letters corroborated by three distinct unchanged frames."""
    pairs: Counter[Pair] = Counter()
    for (left, x, y, right), n in discover(rows).items():
        if "".join(x) == "".join(y):
            continue
        pairs[(x, y)] += n
        # Optional larger Collection. Its unchanged endpoint discriminates
        # otherwise identical exchanges witnessed under different origins.
        if max(len(x), len(y)) < WIDTH:
            if left != START:
                pairs[((left, *x), (left, *y))] += n
            if right != END:
                pairs[((*x, right), (*y, right))] += n
    return Counter({p: n for p, n in pairs.items() if n >= 3})


def save(source: Source) -> None:
    """Write only observations from the selected training text."""
    folder = source.folder()
    folder.mkdir(parents=True, exist_ok=True)
    print("Start", source, flush=True)
    shared = counts(source.rows("train"))
    print(len(shared), "exchanges", shared.total(), "frames", flush=True)
    upper = capitals(source.lines("train"))
    path = folder / "exchanges.tsv"
    partial = path.with_suffix(".part")
    with partial.open("w", encoding="ascii") as out:
        for p in compare(source.rows("train"), shared):
            capital = any(w in upper for w in p.x + p.y)
            print(
                " ".join(p.x),
                " ".join(p.y),
                p.frames,
                p.first,
                p.second,
                p.together,
                int(capital),
                sep="\t",
                file=out,
            )
    partial.replace(path)
    print("Done", path, digest(path), flush=True)


def digest(path: Path) -> str:
    """Hash a file without loading it all at once."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(source: Source) -> Iterator[tuple[Exchange, bool]]:
    """Read all eligible interval changes and their capitalization evidence."""
    with (source.folder() / "exchanges.tsv").open(encoding="ascii") as lines:
        for line in lines:
            x, y, n, a, b, jointly, flag = line.split("\t")
            yield (
                Exchange(
                    tuple(x.split()),
                    tuple(y.split()),
                    int(n),
                    int(a),
                    int(b),
                    int(jointly),
                ),
                bool(int(flag)),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cuts", choices=CUTS, nargs="+")
    parser.add_argument("--part", choices=PARTS, default="full")
    args = parser.parse_args()
    for method in args.cuts:
        save(Source(method, args.part))
