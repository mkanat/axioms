"""Determine whether a proposed extension still has literal support before scoring."""

from __future__ import annotations

import argparse
import tempfile
from collections import Counter
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.interior.audit import ballots
from ai.training.prose.opening.interior.live.rollout.batch import RECORD as PRIOR
from ai.training.prose.opening.interior.live.rollout.batch import WORK
from ai.training.prose.opening.interior.live.rollout.step import COMPARE
from ai.training.prose.opening.interior.mutual.columns.run import METHODS, records
from ai.training.prose.opening.interior.mutual.ledger import MISSING, NAMES
from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.ledger import Matrix, mapped

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.interior.mutual.ledger import Literal, Trial
    from ai.training.prose.opening.ledger import Tokens

HERE = Path(__file__).parent
FOLDER = WORK / "width"
CASES = ("leader", "column", "absent", "unknown", "other")
PACK = Struct("<25I")


class Branch(NamedTuple):
    """A selected G offer with evidence visible at the first request."""

    k: int
    step: int
    evidence: int
    outside: int
    words: Tokens

    def returning(self, width: int) -> bool:
        """Check whether the first disputed position is part of a returned X."""
        return self.step <= self.k < min(6, self.step + width)


class TrialRow(NamedTuple):
    """Original cut, widths and the two fixed continuations."""

    number: int
    row: int
    cut: int
    width: int
    w: int
    pair: Branch
    prefix: Branch

    def encode(self) -> bytes:
        """Store only ordinary unsigned integers."""
        return PACK.pack(
            *self[:5],
            *self.pair[:4],
            *self.pair.words,
            *self.prefix[:4],
            *self.prefix.words,
        )


def read(path: Path) -> Iterator[TrialRow]:
    """Read a fixed-size record per double tie."""
    for r in PACK.iter_unpack(mapped(path)):
        yield TrialRow(
            r[0],
            r[1],
            r[2],
            r[3],
            r[4],
            Branch(r[5], r[6], r[7], r[8], r[9:15]),
            Branch(r[15], r[16], r[17], r[18], r[19:25]),
        )


def classify(
    leading: list[Literal], words: Tokens, k: int, column: Tokens, *, exhaustive: bool
) -> tuple[int, int]:
    """Keep uncertainty when lower-ranked replies could still support an extension."""
    if not 0 < k < 6:
        return 4, 0
    matching = [v for v in leading if v.words[:k] == words[:k]]
    outside = [v for v in matching if v.outside != MISSING]
    if not outside or any(v.words[k] == words[k] for v in outside):
        raise ValueError("Expected the end of this prefix's outside support")
    other = min(outside, key=lambda v: v.outside).words[k]
    if any(v.words[k] == words[k] for v in matching):
        return 0, other
    if column[: k + 1] == words[: k + 1]:
        if exhaustive:
            raise ValueError("Column offer cannot escape an exhaustive literal set")
        return 1, other
    return (2 if exhaustive else 3), other


def branches(
    t: Trial, sites: Matrix, picks: Tokens, prior: Tokens, column: Tokens
) -> tuple[Branch, Branch]:
    """Check the earlier alignment and outside witness at both shared depths."""
    leading = [t.menu.literal(i) for i in range(t.menu.h.a)]
    complete = len(leading) * t.old.votes == t.old.sites
    result = []
    for i, label in enumerate(picks):
        selected = t.menu.alignment(label - t.menu.h.a)
        words = selected.words
        k = prior[1 + i]
        code, other = classify(leading, words, k, column, exhaustive=complete)
        start = 3 + 6 * i
        if prior[start : start + 6] != words or (
            0 < k < 6 and other != prior[21 + 6 * i + k]
        ):
            raise ValueError("Changed earlier branch")
        result.append(Branch(k, sites.site(selected.best).step, code, other, words))
    return result[0], result[1]


def write(split: str) -> None:
    """Use only original votes, selected addresses and column proposals."""
    _, opening, base = directories("full")
    matrix = Matrix(opening)
    tie = ballots(base / f"{split}.ballots")
    prior = PRIOR.iter_unpack(mapped(WORK / f"{split}.table"))
    FOLDER.mkdir(exist_ok=True, parents=True)
    counts: Counter[tuple[str, str]] = Counter()
    with tempfile.TemporaryDirectory(dir=FOLDER) as temp:
        file = Path(temp) / f"{split}.table"
        with file.open("wb") as stream:
            for (t, c, v), r in zip(records(split), prior, strict=True):
                b = next(tie)
                while b.number < c.number:
                    b = next(tie)
                if b.number != c.number or r[:3] != (
                    b.number,
                    c.depth,
                    t.choices.outside,
                ):
                    raise ValueError("Original cut missing")
                picks = (
                    c.labels[METHODS.index("joint")],
                    t.choices.labels[NAMES.index("prefix")],
                )
                a, d = branches(t, matrix, picks, r, v["one_col"])
                for label, x in zip(COMPARE, (a, d), strict=True):
                    counts[(label, CASES[x.evidence])] += 1
                stream.write(
                    TrialRow(
                        b.number, b.row, b.cut, b.width, t.old.width, a, d
                    ).encode()
                )
        file.replace(FOLDER / file.name)
    for (method, status), n in sorted(counts.items()):
        print(method, status, n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    write(parser.parse_args().split)
