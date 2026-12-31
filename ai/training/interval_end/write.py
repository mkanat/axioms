"""Write in the open, with one or more potential closing Masses competing."""

from __future__ import annotations

import argparse
import struct
from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from ai.training.interval_end.collect import WORK
from ai.training.interval_end.observations import Columns
from ai.training.interval_end.population import document, selection
from ai.training.interval_end.roles import LIMIT, NAMES

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.interval_end.observations import Direct, Interval, Value

LOCAL = ("last", "local", "second", "compete")
METHODS = (
    "open",
    "ignore",
    "one",
    "two",
    "near",
    "far",
    "backward",
    "exact",
    "pooled",
    "omitted",
    "letters",
    *NAMES,
    "firm",
    "firm_open",
    "firm_letters",
    "firm_initial",
    "firm_exposure",
    "firm_shuffle",
    "firm_include",
    "firm_one",
    "firm_two",
    "firm_near",
    "firm_far",
    "firm_ignore",
    "firm_reverse",
    "firm_shift",
    "firm_hidden",
)
HEADER = struct.Struct("=iiiiiiiBBH")
RECORD = struct.Struct("=BBBiI")


class Span(NamedTuple):
    """An origin at the requested distance might still be awaiting its endpoint."""

    row: Interval
    width: int
    d: int
    seen: bool


class Winner(NamedTuple):
    """Tie policy for alternatives to the local continuation."""

    size: int
    hits: int
    width: int
    minus_d: int
    minus_z: int
    witnesses: int

    def preferred(self, old: Winner) -> bool:
        """Compare fractions exactly. The raw width count is reserved for later analysis."""
        diff = self.hits * old.size - old.hits * self.size
        return diff > 0 if diff else self[1:5] > old[1:5]


class Outcome(NamedTuple):
    """Preserve the local answer, sparse alternatives and enough to audit choices."""

    last: int
    local: int
    second: int
    compete: int
    width: int
    flags: int
    changes: dict[str, Winner]

    def word(self, name: str) -> int:
        """Return the written spelling id or ABSTAIN."""
        if name in LOCAL:
            return int(getattr(self, name))
        return -self.changes[name].minus_z if name in self.changes else self.local

    def pack(self, row: int, p: int, x: int) -> bytes:
        """Write a header per prompt, including every case where no method offers a change."""
        raw = HEADER.pack(row, p, x, *self[:6], len(self.changes))
        return raw + b"".join(
            RECORD.pack(METHODS.index(k), w.width, -w.minus_d, -w.minus_z, w.witnesses)
            for k, w in self.changes.items()
        )


def eligible(value: Value) -> bool:
    """Require repeated evidence at least once in sixteen opportunities."""
    hits, n = value
    return hits >= 4 and 16 * hits >= n


def firm(value: Value) -> bool:
    """Require that at least one in four such gaps closes at the proposed distance."""
    hits, n = value
    return hits >= 4 and 4 * hits >= n


def spans(c: Columns, prefix: list[int]) -> Iterator[Span]:
    """Keep a closing pending only when its spelling has not crossed the gap."""
    for d in range(2, min(LIMIT, len(prefix)) + 1):
        b = prefix[-d]
        for width in (1, 2):
            if width == 2 and len(prefix) == d:
                continue
            a = 0 if width == 1 else prefix[-d - 1]
            found = c.intervals.get((a, b))
            if found:
                for v in found[d]:
                    yield Span(v, width, d, v.z in prefix[1 - d :])


def roles(c: Columns, cell: Interval, x: int) -> Iterator[tuple[str, Value]]:
    """Use unsplit evidence when an inferred class lacks corroboration."""
    n, h = cell.roles[:2]
    simple = (h, n) if n >= 16 else cell.open
    yield "letters", simple
    kinds = c.roles.categories(x, cell.z) if x > 0 else (0,) * len(NAMES)
    for name, kind in zip(NAMES, kinds, strict=True):
        n, h = cell.roles[2 * kind : 2 * kind + 2]
        yield name, (h, n) if n >= 16 else simple


def focused(span: Span, terminal: Value) -> Iterator[tuple[str, Value]]:
    """Keep the main result separate from its single-origin and short-distance controls."""
    yield "firm_ignore", terminal
    if not span.seen:
        yield "firm", terminal
        yield "firm_one" if span.width == 1 else "firm_two", terminal
        yield "firm_near" if span.d == 2 else "firm_far", terminal


def alternatives(row: Interval) -> Iterator[tuple[str, Value]]:
    """Transpose or withhold evidence without consulting the inferred interior classes."""
    yield "backward", row.backward
    yield "exact", row.exact
    yield "pooled", row.pooled
    yield "omitted", row.omitted
    if row.reflected and firm(row.backward):
        yield "firm_reverse", row.backward
    if firm(row.hidden):
        yield "firm_hidden", row.hidden
    if firm(row.shifted):
        yield "firm_shift", row.shifted


def value(c: Columns, span: Span, x: int) -> Iterator[tuple[str, Value]]:
    """Vary sign, prior closure, distance, width and role while holding the rival fixed."""
    row = span.row
    if eligible(row.open):
        yield "ignore", row.open
        if not span.seen:
            yield "open", row.open
            yield "one" if span.width == 1 else "two", row.open
            yield "near" if span.d == 2 else "far", row.open
            if row.strong and firm(row.open):
                yield "firm_open", row.open
    if not span.seen:
        yield from alternatives(row)
    if not row.roles or (span.seen and not row.strong):
        return
    for name, v in roles(c, row, x):
        if not span.seen:
            yield name, v
        if row.strong and firm(v):
            if name == "terminal":
                yield from focused(span, v)
            elif not span.seen:
                yield "firm_" + name, v


def stronger(hits: int, n: int, local: Direct) -> bool:
    """Keep the local answer on ties, treating abstention as zero evidence."""
    return hits * max(1, local.size) > local.hits * n


def decide(c: Columns, prefix: list[int]) -> Outcome:
    """Predict one unseen token following a prefix whose last spelling is alphabetic."""
    x = prefix[-1]
    width, local = c.nearest(prefix)
    last = c.final[x] if width else local
    second = c.second.get(prefix[-2], local)
    compete = second if stronger(second.hits, second.size, local) else local
    changes: dict[str, Winner] = {}
    flags = 0
    for s in spans(c, prefix):
        if s.row.roles:
            flags |= 1 if not s.seen else 2
            if s.row.strong:
                flags |= 16 if not s.seen else 32
            if eligible(s.row.open):
                flags |= 4 if not s.seen else 8
        for name, v in value(c, s, x):
            if not eligible(v):
                continue
            if name == "firm":
                flags |= 64
            hits, n = v
            if not stronger(hits, n, local):
                continue
            new = Winner(n, hits, s.width, -s.d, -s.row.z, s.row.witnesses)
            if name not in changes or new.preferred(changes[name]):
                changes[name] = new
    return Outcome(
        last.word, local.word, second.word, compete.word, width, flags, changes
    )


STEPS = 6


def extend(
    c: Columns, given: list[int], first: int, *, again: bool, steps: int = STEPS
) -> list[int]:
    """Continue from our own Masses, stopping only at End or the requested length."""
    emitted = [first]
    while emitted[-1] > 0 and len(emitted) < steps:
        prefix = (given + emitted)[-LIMIT - 1 :]
        if again and c.table.words[prefix[-1]].isalpha():
            word = decide(c, prefix).word("firm")
        else:
            word = c.nearest(prefix)[1].word
        emitted.append(word)
    return emitted


def continue_all(
    c: Columns, given: list[int], o: Outcome
) -> tuple[list[int], list[int], list[int]]:
    """Compare all-local, one early intervention and repeated alignments."""
    starting = o.word("firm")
    local = extend(c, given, o.local, again=False)
    once = local if starting == o.local else extend(c, given, starting, again=False)
    repeated = extend(c, given, starting, again=True)
    return local, once, repeated


def retain(index: int, x: int, flags: int) -> bool:
    """Keep every prompt offering a strong closing and a systematic sample of all requests."""
    return x > 0 and (bool(flags & 64) or index % 16 == 0)


def predict(c: Columns, book: str, path: Path) -> int:
    """Persist every answer before scoring against future positions."""
    source = document(c.table, book)
    n = 0
    with (
        path.open("wb") as stream,
        path.with_suffix(".runs").open("w", encoding="utf-8") as runs,
    ):
        for row, p, given in source.requests():
            out = decide(c, given)
            stream.write(out.pack(row, p, given[-1]))
            if retain(n, given[-1], out.flags):
                print(
                    row,
                    p,
                    n,
                    out.flags,
                    *(",".join(map(str, r)) for r in continue_all(c, given, out)),
                    file=runs,
                )
            n += 1
    return n


def show(c: Columns, prompt: list[str]) -> None:
    """Examine the competition at one position of a pretokenized prefix."""
    given = c.table.encode(prompt[-LIMIT - 1 :])
    answers = decide(c, given)
    for label, run in zip(
        ("Local", "Once", "Repeated"), continue_all(c, given, answers), strict=True
    ):
        print(
            label,
            " ".join((c.table.words[t] or "<End>") if t >= 0 else "?" for t in run),
        )
    print("Local width", answers.width)
    for name in chain(LOCAL, METHODS):
        written = answers.word(name)
        print(
            name,
            c.table.words[written] or "<End>" if written >= 0 else "?",
            answers.changes.get(name, ""),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=("dev", "primary", "repeat", "prompt"))
    parser.add_argument("tokens", nargs="*")
    args = parser.parse_args()
    columns = Columns()
    if args.panel == "prompt":
        if len(args.tokens) < 2 or not args.tokens[-1].casefold().isalpha():
            parser.error("Supply at least two tokens ending in a word.")
        show(columns, args.tokens)
    else:
        folder = WORK / args.panel
        folder.mkdir(exist_ok=True)
        total = 0
        for i, name in enumerate(selection(args.panel)):
            total += predict(columns, name, folder / (name + ".bin"))
            print(i + 1, name, total, flush=True)
