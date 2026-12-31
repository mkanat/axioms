"""Issue every available description at zero, then check source availability after writing."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.expand import cards, inputs, judge, ledger

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


def visible(
    source: Path, part: str, cut: int, limit: int | None = None
) -> list[inputs.Request]:
    """Open no paragraph file at all for a zero-position request."""
    if cut:
        return inputs.articles(source, part, cut, limit)
    rows: list[inputs.Request] = []
    with (source / f"{part}.clean.txt").open(encoding="utf-8") as short:
        for i, line in enumerate(short):
            if limit is not None and i >= limit:
                break
            if d := tuple(line.casefold().split()):
                rows.append(inputs.Request(str(i), d, ()))
    return rows


class Observation(NamedTuple):
    """One issued answer, with the article and partner available for scoring when present."""

    row: ledger.Decisions
    article: judge.Article | None
    swapped: bool
    paired: bool


def rows(part: str, cut: int, folder: Path, *, pilot: bool) -> Iterator[Observation]:
    """Keep both directions in a swap only when both paragraphs exist."""
    keys = cards.keys(folder)
    missing: set[int] = set()
    if cut == 0:
        expected = visible(inputs.BASE, part, 0, 500 if pilot else None)
        if [k for k, _ in keys] != [r.key for r in expected]:
            raise ValueError("Zero-cut ledger omitted or reordered a description")
        with (inputs.BASE / f"{part}.first.txt").open(encoding="utf-8") as paragraphs:
            missing = {i for i, p in enumerate(paragraphs) if not p.strip()}
    eligible = judge.articles(part, cut, pilot=pilot)
    main = ledger.read(folder / "primary.ledger")
    for i, (row, (address, j)) in enumerate(zip(main, keys, strict=True)):
        if row.n != i or row.k != cut:
            raise ValueError("Misaligned answer")
        if j != -1 and not (0 <= j < len(keys) and i != j and keys[j][1] == i):
            raise ValueError("Nonreciprocal comparison")
        article = None
        if int(address) not in missing:
            article = next(eligible, None)
            if article is None or int(address) != article.number:
                raise ValueError("Misaligned paragraph")
        paired = article is not None and j != -1 and int(keys[j][0]) not in missing
        yield Observation(row, article, j != -1, paired)
    if next(eligible, None) is not None:
        raise ValueError("Missing answers")


def main() -> None:
    """Project the visible positions before passing any requests to the writer."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("part", choices=("dev", "test"))
    p.add_argument("--cut", type=int, choices=inputs.CUTS)
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    if args.pilot and args.part != "dev":
        p.error("Pilot uses dev only")
    folder = inputs.work(pilot=args.pilot) / args.part
    vocabulary = inputs.index(pilot=args.pilot) / "words"
    for k in inputs.CUTS if args.cut is None else (args.cut,):
        rows_in = visible(inputs.BASE, args.part, k, 500 if args.pilot else None)
        inputs.save(vocabulary, rows_in, folder / str(k), swap=True)


if __name__ == "__main__":
    main()
