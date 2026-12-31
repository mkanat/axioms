"""Use each pair as a Collection and check the third Mass at the required position."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.pairs.audit import FIELDS, read
from ai.training.prose.overlap.pairs.compare import ACROSS, ORDERS, score
from ai.training.prose.overlap.pairs.prepare import CUT, EXCHANGE, SIX, TAGS
from ai.training.prose.overlap.run import compile_scan

if TYPE_CHECKING:
    from ai.training.prose.overlap.pairs.audit import Answer


GROUP = Struct("<4I")
LINK = Struct("<6I")
CROSS = Struct("<10I")
WITNESS = Struct("<13I")


def new(tag: Answer) -> bool:
    """Use individually known Masses, a new six and a clear paragraph."""
    clear, known, _, observed = tag
    return bool(clear and known and not observed)


def survivors(reply: Answer, cells: Answer) -> list[Answer]:
    """Retain distinct arrangements satisfying all fifteen signed pairs."""
    result: dict[Answer, None] = {}
    for i, (perm, offsets) in enumerate(ORDERS):
        if score(cells, offsets)[0] == 15:
            order = (reply[0], *(reply[j] for j in perm), reply[-1])
            result[order] = None
        elif i == 0:
            return []
    return list(result)


class Panels:
    """Keep the exact earlier assignments, their tags and signed pair evidence."""

    def __init__(self, root: Path, split: str) -> None:
        """Read only completed tables from the earlier study."""
        self.path = root / "prose" / "overlap" / "pairs" / split
        self.letters = (root / "prose" / split / "letters").read_bytes()
        self.cuts = list(read(CUT, self.path / "cuts"))
        self.tags = list(read(TAGS, self.path / "tags"))
        self.replies = list(read(SIX, self.path / "author"))
        self.cells = list(read(FIELDS, self.path / "author.cells"))

    def orders(self, stage: Path) -> None:
        """Take the existing one-per-article panel and require a real ambiguity."""
        total = cases = 0
        with (
            (stage / "groups").open("wb") as meta,
            (stage / "orders").open("wb") as out,
        ):
            for i, (cut, tag) in enumerate(zip(self.cuts, self.tags, strict=True)):
                if cut[3] and new(tag):
                    choices = survivors(self.replies[i], self.cells[i])
                    if len(choices) > 1:
                        meta.write(GROUP.pack(i, cut[0], tag[2], len(choices)))
                        for choice in choices:
                            out.write(SIX.pack(*choice))
                        cases += 1
                        total += len(choices)
        print("openings", cases, "orders", total, flush=True)

    def lexical(self, k: int, i: int, j: int) -> bool:
        """Require alphabetic origins, shared endings and distinct lexical choices."""
        a, b = self.replies[i][0], self.replies[j][0]
        required = (*self.cuts[i][-k - 1 :], self.cuts[j][-k - 1], a, b)
        return a != b and all(self.letters[x] for x in required)

    def full(self, i: int, j: int, cells: Answer) -> bool:
        """Require every crossing pair under both assignments."""
        rows = (self.cells[i][15:], self.cells[j][15:], cells[:15], cells[15:])
        return all(score(row, ACROSS)[0] == 15 for row in rows)

    def exchanges(self, stage: Path) -> None:
        """Take both assignments when every crossing pair is observed."""
        pairs = read(EXCHANGE, self.path / "exchanges")
        swapped = read(FIELDS, self.path / "author.exchanges")
        total = [0] * 4
        with (stage / "links").open("wb") as meta, (stage / "cross").open("wb") as out:
            for (k, i, j, sparse), cells in zip(pairs, swapped, strict=True):
                if new(self.tags[i]) and new(self.tags[j]) and self.full(i, j, cells):
                    alpha = self.tags[i][2] and self.tags[j][2]
                    meta.write(LINK.pack(k, i, j, sparse, self.lexical(k, i, j), alpha))
                    for origin, reply in ((i, i), (j, j), (i, j), (j, i)):
                        out.write(
                            CROSS.pack(
                                *self.cuts[origin][-5:], *self.replies[reply][:5]
                            )
                        )
                    total[k - 1] += 1
        print("exchanges by shared length", *total, flush=True)


def prepare(root: Path, split: str, stage: Path) -> None:
    """Release the source tables before the large text scan."""
    panels = Panels(root, split)
    panels.orders(stage)
    panels.exchanges(stage)


def run(root: Path, split: str) -> None:
    """Publish verified-shape queries and their first training witnesses."""
    directory = root / "prose" / "overlap" / "collections"
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory) as temp:
        stage = Path(temp)
        (stage / "collections").mkdir()
        prepare(root, split, stage)
        subprocess.run(
            [
                compile_scan("collections/observe", stage),
                root / "links" / "index" / "text",
                stage,
            ],
            check=True,
        )
        result = directory / split
        result.mkdir(exist_ok=True)
        for file in stage.iterdir():
            if file.is_file():
                file.replace(result / file.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    base = ROOT / "prose" / "pilot" if args.pilot else ROOT
    run(base, args.split)
