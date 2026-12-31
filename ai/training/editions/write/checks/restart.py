"""Score exact restarts on the writer's own text, using sealed adjacent requests."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from itertools import permutations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.editions.overlap import flagged
from ai.training.editions.write.checks.audit import EDITIONS, ROOT, pairs

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Text = tuple[str, ...]
END = "[End]"
WIDTH = 6


class Reply(NamedTuple):
    """Read enough evidence to locate the first change of origin."""

    output: Text
    x: int
    y: int
    seen: int
    take: int
    height: int
    first: str
    second: str
    ledger: str

    @property
    def room(self) -> int:
        """Count the positions in this proposal beyond the opening."""
        return self.height - self.seen


def read(path: Path) -> Iterator[Reply]:
    """Read the fixed Strong column and its steps."""
    with path.open(encoding="utf-8") as saved:
        columns = next(saved).split()
        out, moves = columns.index("strong"), columns.index("ledger")
        for row in saved:
            fields = row.rstrip("\n").split("\t")
            first, *tail = fields[moves].split(" ", 2)
            x, y, seen, take, height = map(int, first.split(",", 5)[:5])
            if int(fields[0]) != y + seen or height <= seen:
                raise ValueError("Missing first move")
            yield Reply(
                tuple(fields[out].split()),
                x,
                y,
                seen,
                take,
                height,
                first,
                tail[0] if tail else "",
                fields[moves],
            )


def exact(
    path: dict[int, Reply], target: Text, begin: int, stop: int, *, collection: bool
) -> bool:
    """Advance only over correctly predicted history. Stop on the first miss."""
    i = begin
    while i < stop:
        reply = path[i]
        width = min(reply.room, stop - i) if collection else 1
        if reply.output[:width] != target[i : i + width]:
            return False
        i += width
    return True


def recover(path: dict[int, Reply], target: Text, q: int) -> bool:
    """Within six positions, restart only at a boundary with an earlier new origin."""
    i, end = q, q + WIDTH
    while i < end:
        start = i
        reply = path[start]
        for step in reply.ledger.split():
            x, _, seen, take, height = map(int, step.split(",", 5)[:5])
            stop = min(i + height - seen, end)
            if stop <= i:
                raise ValueError("Empty motion")
            if reply.output[i - start : stop - start] != target[i:stop]:
                return False
            i = stop
            if i == end:
                return True
            if path[i].x < x + take:
                break
        else:
            raise ValueError("Forecast ended early")
    return True


class Results(NamedTuple):
    """Keep the uninterrupted decision sequence and the new placements."""

    normal: bool
    once: bool | None
    each: bool
    units: bool
    back: bool | None
    recover: bool | None


def attempt(
    path: dict[int, Reply], target: Text, q: int, *, whole: bool, budget: int
) -> Results:
    """Test exact six or the complete remaining text with its terminal symbol."""
    end = len(target) if whole else q + WIDTH
    old = path[q].output
    normal = old == target[q:] if whole else old[:WIDTH] == target[q:end]
    once = back = repeated = None
    if not whole:
        once = old[0] == target[q] and path[q + 1].output[:5] == target[q + 1 : end]
        restart = (
            old[0] == target[q]
            and path[q].room == 1
            and path[q + 1].x < path[q].x + path[q].take
        )
        back = once if restart else normal
        repeated = old[0] == target[q] and recover(path, target, q)
    if old[0] != target[q] or end - q > budget:
        return Results(
            normal, once, each=False, units=False, back=back, recover=repeated
        )
    return Results(
        normal,
        once,
        exact(path, target, q, end, collection=False),
        exact(path, target, q, end, collection=True),
        back,
        repeated,
    )


@dataclass
class Counts:
    """Compare ways to start again with the same old answers."""

    total: int = 0
    normal: int = 0
    once_gain: int = 0
    once_loss: int = 0
    each_gain: int = 0
    each_loss: int = 0
    units_gain: int = 0
    units_loss: int = 0
    split_gain: int = 0
    split_loss: int = 0
    back_gain: int = 0
    back_loss: int = 0
    recover_gain: int = 0
    recover_loss: int = 0

    def add(self, r: Results) -> None:
        """Keep gains and losses paired on each request."""
        self.total += 1
        self.normal += r.normal
        if r.once is not None:
            self.once_gain += r.once and not r.normal
            self.once_loss += r.normal and not r.once
        if r.back is not None and r.recover is not None:
            self.back_gain += r.back and not r.normal
            self.back_loss += r.normal and not r.back
            self.recover_gain += r.recover and not r.normal
            self.recover_loss += r.normal and not r.recover
        self.each_gain += r.each and not r.normal
        self.each_loss += r.normal and not r.each
        self.units_gain += r.units and not r.normal
        self.units_loss += r.normal and not r.units
        self.split_gain += r.each and not r.units
        self.split_loss += r.units and not r.each


def classify(old: Reply, new: Reply) -> str:
    """Compare the next origins after writing the exact same extra position."""
    boundary = old.room == 1
    x = old.x + old.take if boundary else old.x
    y = old.y + old.height if boundary else old.y
    label = "boundary" if boundary else "inside"
    if x != new.x:
        return label + ("_back" if new.x < x else "_ahead")
    if y != new.y:
        return label + "_other_y"
    if boundary and (old.second != new.first or old.output[1:6] != new.output[:5]):
        raise ValueError("Same boundary and history led to a different action")
    return label + "_same"


@dataclass
class Moves:
    """Reasons to revisit the next decision after a correct first token."""

    positions: int = 0
    changed: int = 0
    correct: int = 0
    gain: int = 0
    loss: int = 0
    fives: int = 0
    changed5: int = 0
    correct5: int = 0
    gain5: int = 0
    loss5: int = 0

    def add(self, old: Reply, new: Reply, following: Text) -> None:
        """Count End for the next position. Require five real tokens for exact five."""
        a, b = old.output[1:6], new.output[:5]
        self.positions += 1
        self.changed += a[0] != b[0]
        self.correct += a[0] == following[0]
        self.gain += b[0] == following[0] != a[0]
        self.loss += a[0] == following[0] != b[0]
        if len(following) > 5:
            want = following[:5]
            self.fives += 1
            self.changed5 += a != b
            self.correct5 += a == want
            self.gain5 += b == want != a
            self.loss5 += a == want != b


def openings(
    split: str, direction: str
) -> Iterator[tuple[int, str, Text, dict[int, Reply]]]:
    """Bundle adjacent ledgers within each citation, without crossing rows."""
    folder = ROOT / "write" / direction
    starts = (
        None if direction.endswith("-words") else read(folder / f"{split}.start.tsv")
    )
    ledgers = read(folder / f"{split}.tsv")
    for row, (source, target) in enumerate(pairs(direction, split)):
        path = {q: next(ledgers) for q in range(1, len(target) + 1)}
        if starts is not None:
            path[0] = next(starts)
        if any(reply.y + reply.seen != q for q, reply in path.items()):
            raise ValueError("Cuts changed")
        yield row, source, (*target, END), path
    if next(ledgers, None) or (starts is not None and next(starts, None)):
        raise ValueError("Unmatched ledgers")


class Study(NamedTuple):
    """Share only the overlap screen and summaries across independent directions."""

    flags: set[int]
    keys: list[str]
    moves: defaultdict[str, Moves]
    books: defaultdict[str, Counts]


def analyze(split: str, direction: str, study: Study) -> None:
    """Score one direction and accumulate the book and transition checks."""
    flags, keys, moves, books = study
    panels: defaultdict[str, Counts] = defaultdict(Counts)
    for row, source, y, path in openings(split, direction):
        lexical = set(source.split())
        budget = WIDTH * (len(source.split()) + 1)
        final = len(y) - 1
        for q in range(final):
            if q == 0 and q not in path:
                continue
            old = path[q]
            if q:
                lexical.add(y[q - 1])
                if old.output[0] == y[q]:
                    fresh = path[q + 1]
                    label = classify(old, fresh)
                    moves[label].add(old, fresh, y[q + 1 : q + 7])
            if final - q < WIDTH:
                continue
            r = attempt(path, y, q, whole=False, budget=budget)
            if q in {0, WIDTH}:
                panels["start" if q == 0 else "at6"].add(r)
                whole = attempt(path, y, q, whole=True, budget=budget)
                panels["whole_start" if q == 0 else "whole_at6"].add(whole)
            if q:
                panels["all"].add(r)
                books[keys[row]].add(r)
                if row not in flags:
                    panels["clear"].add(r)
                    if any(
                        w[0].isalnum() and w not in lexical for w in y[q : q + WIDTH]
                    ):
                        panels["clear_new"].add(r)
    for panel, score in sorted(panels.items()):
        values = [
            "-"
            if panel.startswith("whole") and k.startswith(("once", "back", "recover"))
            else v
            for k, v in vars(score).items()
        ]
        print(direction, panel, *values, flush=True)


def run(split: str, tasks: list[str]) -> None:
    """Check all openings in each requested direction and compare totals."""
    flags = flagged(split)
    if split == "test":
        flags.update(flagged(split, "dev"))
    with (ROOT / f"{split}.ids").open(encoding="utf-8") as data:
        keys = [line.split()[0] for line in data]
    moves: defaultdict[str, Moves] = defaultdict(Moves)
    books: defaultdict[str, Counts] = defaultdict(Counts)
    print("direction panel", *vars(Counts()))
    for d in tasks:
        analyze(split, d, Study(flags, keys, moves, books))
    for name, mass in sorted(books.items()):
        print("book", name, *vars(mass).values())
    print("origin state", *vars(Moves()))
    for tag, entry in sorted(moves.items()):
        print("origin", tag, *vars(entry).values())
    if (
        sum(m.gain5 for m in moves.values()) != sum(b.once_gain for b in books.values())
        or sum(m.loss5 for m in moves.values())
        != sum(b.once_loss for b in books.values())
        or sum(m.correct5 for m in moves.values())
        != sum(b.normal for b in books.values())
    ):
        raise ValueError("Inconsistent counts inside and outside the first-token check")
    backwards = moves["boundary_back"]
    if backwards.gain5 != sum(
        b.back_gain for b in books.values()
    ) or backwards.loss5 != sum(b.back_loss for b in books.values()):
        raise ValueError("Backward counts changed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("directions", nargs="*")
    parser.add_argument("--words", action="store_true")
    args = parser.parse_args()
    selected = args.directions or ["-".join(v) for v in permutations(EDITIONS, 2)]
    run(args.split, [d + ("-words" if args.words else "") for d in selected])
