"""Collect pairs by letter order and recover the earlier writing prompts by ID."""

from __future__ import annotations

from collections import defaultdict
from itertools import accumulate
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import ROOT
from ai.training.corpus.tatoeba import DEST
from ai.training.movement_letters.motions import (
    LETTERS,
    MIN_ROW,
    WORK,
    Rotation,
    matches,
    signs,
)
from ai.training.movement_letters.panels import project
from ai.training.movement_letters.rotations.model import render
from ai.training.questions.panel import HERE, priority
from ai.training.questions.transfer import SOURCES
from ai.training.wordspaces.stream import OUTPUT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.movement_letters.rotations.model import Cuts


class Pair(NamedTuple):
    """One observed statement and question with every explanation retained."""

    left: str
    right: str
    options: Cuts

    def valid(self, originals: dict[str, tuple[str, ...]]) -> Cuts:
        """Check the two proposed word edges in each original projected row."""
        statement, question = originals[self.left], originals[self.right]
        s = set(accumulate(map(len, statement)))
        q = set(accumulate(map(len, question)))
        valid = []
        for cut in self.options:
            if (
                render(cut, ".") != "".join(statement) + "."
                or render(cut, "?") != "".join(question) + "?"
            ):
                raise ValueError("Incorrectly aligned source IDs")
            i, j = len(cut.opening), len(cut.head)
            if {i, i + j} <= s and {j, i + j} <= q:
                valid.append(cut)
        return tuple(valid)


def training_pairs() -> list[Pair]:
    """Recover the original training choices from the letter search."""
    by_id: dict[tuple[str, str], list[Rotation]] = defaultdict(list)
    sizes = {}
    with (WORK / "motions.tsv").open(encoding="ascii") as data:
        for row in data:
            a, h, t, left, right, n = row.split()
            by_id[(left, right)].append(Rotation(a, h, t))
            sizes[(left, right)] = int(n)
    pairs = []
    for key, options in by_id.items():
        if sizes[key] != len(options) or len(set(options)) != len(options):
            raise ValueError("Missing or repeated cut")
        pairs.append(Pair(*key, tuple(options)))
    return pairs


def discover(split: str) -> list[Pair]:
    """Apply the same search independently within one held-out split."""
    statements: dict[str, str] = {}
    questions: dict[str, str] = {}
    with (
        (LETTERS / f"{split}.letters").open(encoding="ascii") as rows,
        (DEST / f"{split}.ids").open(encoding="ascii") as ids,
    ):
        for line, uid, end in zip(rows, ids, signs(split), strict=True):
            body = line.strip().lower()
            if end and len(body) >= MIN_ROW:
                if not body.isalpha():
                    raise ValueError("Invalid projected row")
                (statements if end == "." else questions).setdefault(body, uid.strip())
    return [
        Pair(statements[statement], uid, tuple(cuts))
        for q, uid in questions.items()
        for statement, cuts in matches(q, statements).items()
    ]


def projected_answers(split: str, pairs: list[Pair]) -> dict[Pair, Cuts]:
    """Read the spaces for evaluation only."""
    targets = {uid for pair in pairs for uid in pair[:2]}
    with (
        (OUTPUT / "tatoeba" / f"{split}.orig").open(encoding="ascii") as rows,
        (DEST / f"{split}.ids").open(encoding="ascii") as ids,
    ):
        originals = {
            uid.strip(): tuple(row.lower().split())
            for row, uid in zip(rows, ids, strict=True)
            if uid.strip() in targets
        }
    return {p: p.valid(originals) for p in pairs}


def panel_ids(panel: str) -> set[str]:
    """Read just the ID column from the frozen list of prompts."""
    with (HERE / f"{panel}.tsv").open(encoding="ascii") as rows:
        return {row.partition("\t")[0] for row in rows}


def prompts() -> Iterator[tuple[str, str, str]]:
    """Recover the two panels without repeating sampling or reading writer answers."""
    test = panel_ids("test")
    with (
        (DEST / "test.txt").open(encoding="utf-8") as rows,
        (DEST / "test.ids").open(encoding="ascii") as ids,
    ):
        for row, number in zip(rows, ids, strict=True):
            uid = number.strip()
            if uid in test:
                test.remove(uid)
                yield "tatoeba", uid, "".join(project(tuple(row.split())))
    transfer = panel_ids("transfer")
    for source in SOURCES:
        with (ROOT / source / "test.txt").open(encoding="utf-8") as rows:
            for i, row in enumerate(rows):
                uid = priority(f"transfer/{source}/{i}").hex()[:16]
                if uid in transfer:
                    transfer.remove(uid)
                    tokens = tuple(row.split())
                    while tokens[-2:] == ("?", "?"):
                        tokens = tokens[:-1]
                    yield source, uid, "".join(project(tokens))
    if test or transfer:
        raise ValueError("Missing writing requests")
