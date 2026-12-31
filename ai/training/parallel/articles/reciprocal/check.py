"""Check each strict intervention using independent literal placement questions."""

from __future__ import annotations

import argparse
import json
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.articles import positions
from ai.training.parallel.articles.adapt import Move, Reading
from ai.training.parallel.articles.gaps import Change, Probe
from ai.training.parallel.articles.origins import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.positions import Key

WORK = OUT / "reciprocal"


class Claims(NamedTuple):
    """Restore the exact chosen signed positions before checking their outcomes."""

    key: tuple[int, int]
    choices: dict[str, Move]

    @classmethod
    def read(cls, line: str) -> Claims:
        """Check both probe directions and the recorded decision on each line."""
        row, cut, chosen = json.loads(line)
        movements = {}
        for rule, (change, level, old, new, crossed) in chosen.items():
            i, old_word, before, after = change
            probes = [
                Probe(tuple(block), sign, tuple(edge), tuple(m), tuple(stop))
                for block, sign, edge, m, stop in (before, after)
            ]
            gap = Change(i, tuple(old_word), probes[0], probes[1])
            if gap.before.with_mass(gap.after.fixed) != gap.after:
                raise ValueError("Different frames")
            readings = [
                Reading(word, pages, total, tuple(proof))
                for word, pages, total, proof in (old, new)
            ]
            move = Move(gap, level, readings[0], readings[1], crossed)
            if (
                rule not in move.rules()
                or move.old.term != " ".join(gap.previous).casefold()
            ):
                raise ValueError("Invalid signed evidence")
            movements[rule] = move
        if "two" in movements and "majority" not in movements:
            raise ValueError("Missing majority proposal")
        return cls((row, cut), movements)


def claims(split: str) -> Iterator[Claims]:
    """Read only previously recorded observations, with no author words."""
    with (OUT / f"{split}.evidence").open(encoding="utf-8") as f:
        for line in f:
            yield Claims.read(line)


def path(probe: Probe, occupant: Row, level: int) -> Key:
    """Reconstruct a complete ordered sequence on either side of the origin."""
    opposite = probe.opposite if level & 1 else ()
    width = 2 if level & 2 else 1
    if width > len(probe.outside):
        raise ValueError("Requested position beyond the visible frame")
    if probe.direction == 1:
        terms = opposite + probe.fixed + occupant + probe.outside[:width]
    elif probe.direction == -1:
        terms = probe.outside[-width:] + occupant + probe.fixed + opposite
    else:
        raise ValueError("Missing direction")
    return positions.query(probe.omit, terms)


def checks(move: Move) -> Iterator[tuple[Key, int]]:
    """Require two supporting pages each way and no observed crossed placement."""
    old, new = tuple(move.old.term.split()), tuple(move.new.term.split())
    yield path(move.gap.before, old, move.level), 2
    yield path(move.gap.after, new, move.level), 2
    yield path(move.gap.before, new, 0), 0
    yield path(move.gap.after, old, 0), 0


def audit(split: str) -> None:
    """Check every recorded strict proposal before applying any overlap filter."""
    expected: dict[Key, int] = {}
    n = 0
    for item in claims(split):
        if "two" in item.choices:
            n += 1
            for key, answer in checks(item.choices["two"]):
                if expected.setdefault(key, answer) != answer:
                    raise ValueError("Conflicting literal requirements")
    source = WORK / f"{split}.audit"
    positions.count(source, expected)
    positions.verify(source, step=1)
    if positions.read(source) != expected:
        raise ValueError("Literal observations disagree")
    print(
        split,
        n,
        "decisions",
        sum(expected.values()),
        "distinct-query witnesses",
        sum(v == 0 for v in expected.values()),
        "absence checks",
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    audit(cli.parse_args().split)
