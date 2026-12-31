# ruff: file-ignore[pytest-unittest-assertion]
"""Search synthetic texts for changed intervals of every width and absent pairs."""

from __future__ import annotations

import subprocess
import unittest
from itertools import accumulate, pairwise, product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.combined.chains.pieces import QUERY
from ai.training.prose.combined.chains.run import records
from ai.training.prose.combined.chains.test_chains import save
from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.live.names import Words

TARGET = tuple(range(1, 13))


def pieces(rows: tuple[Words, ...]) -> set[Words]:
    """Enumerate every positive contiguous interval without crossing a boundary."""
    return {
        r[p:q] for r in rows for p in range(len(r)) for q in range(p + 1, len(r) + 1)
    }


def profiles(target: Words, supply: set[Words]) -> tuple[int, int, int]:
    """Compare entire observed intervals independently with every possible split."""
    any_mask = 0
    internal = 0
    single = 0
    for donor in supply:
        if len(donor) < 9 or len(donor) > 15:
            continue
        for x in range(4):
            y = 12 - len(donor) + x
            if not 0 <= y <= 3 or (not x and not y):
                continue
            for a in range(13 - y):
                if target[:a] != donor[:a] or target[a + y :] != donor[a + x :]:
                    continue
                bit = 1 << (4 * x + y)
                any_mask |= bit
                if a >= 2 and a + y <= 10:
                    internal |= bit
                if x == 1 and y == 1:
                    single |= 1 << a
    return any_mask, internal, single


def index(root: Path, training: tuple[Words, ...]) -> None:
    """Construct the posting lists for one tiny corpus."""
    folder = root / "links/index"
    text = [0, 0]
    for row in training:
        text.extend((*row, 0))
    entries = [[] for _ in range(max(text) + 1)]
    for i, x in enumerate(text):
        if x:
            entries[x].append(i)
    for group in entries:
        group.sort(key=lambda p: (text[p - 1], text[p - 2] if text[p - 1] else 0))
    save(folder / "text", text)
    save(folder / "positions", (p for group in entries for p in group))
    save(folder / "counts", accumulate(map(len, entries), initial=0))


def ask(
    root: Path,
    program: Path,
    target: Words,
    supplied: tuple[Words, Words],
    training: set[Words],
) -> dict[str, int]:
    """Use one unrelated full copy, one earlier paragraph, and the current opening."""
    prior, prefix = supplied
    rows = (target, prior, prefix + target)
    widths = [
        max((k for k in range(1, i + 1) if row[i - k : i] in training), default=0)
        for row in rows
        for i in range(1, len(row) + 1)
    ]
    folder = root / "prose"
    text = [0, 0]
    starts = [2]
    for row in rows:
        text.extend((*row, 0))
        starts.append(len(text))
    save(folder / "dev/text", text)
    save(folder / "dev/pages", (0, 1, 1))
    save(folder / "dev/starts", starts)
    save(
        folder / "literal/dev.one",
        (v for w in widths for v in (w, 0, 0, 0, 0, 0, 0, 0)),
    )
    n = len(widths) - 13
    (root / "requests").write_bytes(QUERY.pack(n, 2, len(prefix), 12))
    subprocess.run(
        [program, root, "dev", "pilot", root / "requests", root / "results"],
        check=True,
        capture_output=True,
    )
    return {k: int(v) for k, v in next(records(root / "results")).items()}


def variants() -> Iterator[tuple[Words, tuple[Words, ...], Words, Words]]:
    """Vary length on both sides, including insertions, deletions and empty lefts."""

    def changed(a: int, x: int, y: int) -> Words:
        return TARGET[:a] + (13, 14, 15)[:x] + TARGET[a + y :]

    for x, y in product(range(4), repeat=2):
        if x or y:
            yield TARGET, (changed(2, x, y),), changed(5, x, y), changed(10 - y, x, y)
            edge = 0 if y else 1
            yield (
                TARGET,
                (changed(12 - y - edge, x, y),),
                changed(edge, x, y),
                changed(1, x, y),
            )
    yield (1,) * 12, ((1,) * 10,), (1,) * 9, (1,) * 11
    yield TARGET, (TARGET[:4], TARGET[4:8], TARGET[8:]), TARGET[:4], TARGET[8:]


class TestInterval(unittest.TestCase):
    """Check all returned profiles against actual sequence enumeration."""

    def test_all_widths(self) -> None:
        """Force every gap width, including absent triples and shifted boundaries."""
        with TemporaryDirectory() as where:
            root = Path(where)
            program = compile_program("combined/chains/interval", root)
            for target, training, earlier, prefix in variants():
                with self.subTest(training=training, earlier=earlier, prefix=prefix):
                    index(root, training)
                    sources = {
                        "T": pieces(training),
                        "E": pieces((earlier,)),
                        "P": pieces((prefix,)),
                    }
                    row = ask(root, program, target, (earlier, prefix), sources["T"])
                    combined = set().union(*sources.values())
                    missing = sum(
                        1 << k
                        for k, pair in enumerate(pairwise(target))
                        if pair not in combined
                    )
                    self.assertEqual(row["missing"], missing)
                    for s, words in sources.items():
                        found = tuple(
                            row[s + "_" + k] for k in ("any", "internal", "single")
                        )
                        self.assertEqual(found, profiles(target, words))
