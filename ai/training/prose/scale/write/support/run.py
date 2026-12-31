"""Recount changed votes and ties in the later corpus before scoring."""

from __future__ import annotations

import argparse
import time
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.free.sample import read
from ai.training.prose.live.engine import Console, numbers, short
from ai.training.prose.run import compile_program, home
from ai.training.prose.scale.shared import DENOMINATORS, TAGS, folder, sample, training
from ai.training.prose.scale.write.choices import LITERAL
from ai.training.prose.scale.write.ledger import (
    check,
    decisions,
    manifest,
    parents,
    placements,
    root,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.prose.free.sample import Opening
    from ai.training.prose.live.names import Words
    from ai.training.prose.scale.write.ledger import Position


def group(tag: str) -> int:
    """Give the previous draw its label in the original article file."""
    if tag not in TAGS[:-1]:
        raise ValueError(tag)
    return DENOMINATORS.index(int(tag[1:])) + len(DENOMINATORS) * int(tag[0] == "b")


class Votes(NamedTuple):
    """Answers before inclusion, after inclusion and after widening."""

    a: Words
    b: Words
    c: Words


class Earlier(NamedTuple):
    """Counts and leaders at the tied alignment."""

    old: int
    total: int
    previous: int
    current: int
    winners: Votes


class Probe(NamedTuple):
    """One literal vote compared at all three alignments."""

    o: Opening
    old: Position
    later: Position
    method: str
    answers: Votes

    @property
    def column(self) -> bool:
        """For a column vote only the first position can affect +1."""
        return self.method == "one_col"

    def winner(self, p: Position) -> int:
        """Get the appropriate number of positions supporting the winner."""
        return p.column_votes if self.column else p.whole_votes

    @property
    def revisit(self) -> bool:
        """Only these cases can possibly change under retained-first order."""
        p = self.later
        return (
            self.old.width == p.width
            and self.old.sites < p.sites
            and bool(p.flags & (4 if self.column else 1))
        )


def ballot(path: Path) -> Iterator[tuple[int, Words, Words]]:
    """Take the entire One reply and the first position of One column."""
    whole = decisions(path, "one")
    column = decisions(path, "one_col")
    for (n, a), (m, b) in zip(whole, column, strict=True):
        if n != m:
            raise ValueError("Mismatched literal requests")
        yield n, a.through, b.through[:1]


def questions(ledger: Path, previous: Path, current: Path) -> Iterator[Probe]:
    """Select changes and potentially affected ties without the reference text."""
    earlier = previous.parent if previous.name == "dense" else previous
    same = current / f"from-{earlier.name}"
    streams = zip(
        read(ledger),
        placements(previous),
        placements(current),
        ballot(previous),
        ballot(same),
        ballot(current),
        strict=True,
    )
    for o, a, c, first, second, third in streams:
        if not o.n == a.n == c.n == first[0] == second[0] == third[0]:
            raise ValueError("Unmatched decisions")
        for k, x, y, z in zip(LITERAL, first[1:], second[1:], third[1:], strict=True):
            q = Probe(o, a, c, k, Votes(x, y, z))
            if (a.width == c.width and y != z) or a.width > c.width or c.width > o.cut:
                raise ValueError("Incompatible widths")
            if x != y or y != z or q.revisit:
                yield q


class Prefix:
    """Give the search only the previously issued overlap with training."""

    def __init__(self, path: Path) -> None:
        """Open the text and row starts, without any reference tables."""
        self.text = memoryview(mapped(path / "text")).cast("I")
        self.starts = memoryview(mapped(path / "starts")).cast("I")

    def visible(self, q: Probe) -> Words:
        """Stop at the same last visible Mass the writer received."""
        cut = self.starts[q.o.row] + q.o.cut
        if cut - q.o.row - 3 != q.o.n or q.later.width > q.o.cut:
            raise ValueError("Invalid opening")
        return tuple(self.text[cut - q.later.width : cut])


class Counter:
    """Count proposals by using their final Mass as the new origin."""

    def __init__(self, program: Console) -> None:
        """Keep matching requests shared within a single training corpus."""
        self.reader = program
        self.cache: dict[Words, int] = {}
        self.reordered: dict[tuple[int, bool, Words], Earlier] = {}
        self.lookups = 0
        self.enumerated = 0

    def count(self, words: Words) -> int:
        """Use a final zero to request an exact End."""
        if words not in self.cache:
            if len(self.cache) >= 65536:
                self.cache.clear()
            self.cache[words] = int(self.reader.ask("N " + numbers(words)))
            self.lookups += 1
        return self.cache[words]

    def support(self, w: Words, proposals: Votes) -> Words:
        """Return the count for every proposed spelling at that width."""
        return tuple(self.count(w + d) if d and w else 0 for d in proposals)

    def order(self, w: Words, code: int, *, column: bool) -> Earlier:
        """Enumerate all tied leaders and put the articles retained from A first."""
        key = (code, column, w)
        if key not in self.reordered:
            task = "C" if column else "W"
            record = self.reader.ask(f"{task} {code} {numbers(w)}")
            fields = tuple(map(int, record.split()))
            if len(fields) != 23 or fields[9] != fields[16]:
                raise ValueError("Bad vote response")
            leaders = Votes(
                *(
                    fields[j : j + 1] if column else short(fields[j : j + 6])
                    for j in (3, 10, 17)
                )
            )
            self.reordered[key] = Earlier(
                fields[0], fields[1], fields[2], fields[9], leaders
            )
            self.enumerated += 1
        return self.reordered[key]

    def replay(self, q: Probe, w: Words, code: int) -> Words:
        """Require reproduction of both training draws before reordering."""
        if not q.revisit:
            return q.answers.c
        old, n, before, after, v = self.order(w, code, column=q.column)
        if (old, n, before, after) != (
            q.old.sites,
            q.later.sites,
            q.winner(q.old),
            q.winner(q.later),
        ):
            raise ValueError(("Recount mismatch", q))
        if v.a != q.answers.a or v.b != q.answers.c:
            raise ValueError(("Recount leader", q, v))
        return v.c


class Measures(NamedTuple):
    """Support for each choice at both widths, followed by a reordered vote."""

    at_old: Words
    at_new: Words
    reordered: Words


def observe(q: Probe, s: Counter, visible: Words, code: int) -> Measures:
    """Check every subset, leader and survival implication used by the analysis."""
    small = visible[-q.old.width :] if q.old.width else ()
    left = s.support(small, q.answers)
    right = s.support(visible, q.answers)
    if left[1] != max(left) or left[0] < q.winner(q.old):
        raise ValueError(("Could not retain old ballots", q, left))
    if right[2] != max(right) or right[2] != q.winner(q.later):
        raise ValueError(("Different elected evidence", q, right))
    if small and any(x < y for x, y in zip(left, right, strict=True)):
        raise ValueError(("Wider has extra votes", q))
    changed = s.replay(q, visible, code)
    if changed != q.answers.c and s.count(visible + changed) != right[2]:
        raise ValueError(("Reordering elected fewer votes", q))
    return Measures(left, right, changed)


HEADER = "n method w v a b c d wa wb wc va vb vc".replace(" ", "\t")


def publish(
    probes: Iterator[Probe], index: Counter, previous: str, source: Prefix, out: TextIO
) -> int:
    """Preserve all changes and tied cases without scoring any of them."""
    code = group(previous)
    n = 0
    print(HEADER, file=out)
    for q in probes:
        smaller, larger, d = observe(q, index, source.visible(q), code)
        print(
            q.o.n,
            q.method,
            q.old.width,
            q.later.width,
            *map(numbers, q.answers),
            numbers(d),
            *smaller,
            *larger,
            sep="\t",
            file=out,
        )
        n += 1
    return n


def issue(base: Path, split: str, tag: str, binary: Path) -> None:
    """Append an independent seal without modifying the original ledgers."""
    previous = parents(tag)
    if not previous:
        return
    where = root(base, split)
    final = where / "support" / tag
    final.parent.mkdir(exist_ok=True)
    source = Prefix(base / "prose" / split)
    for req in (*previous, tag):
        check(where / req)
    start = time.monotonic()
    with TemporaryDirectory(dir=final.parent) as tmp, ExitStack() as stack:
        stage = Path(tmp)
        console = Console(stack, binary, training(base, tag), folder(base) / "groups")
        index = Counter(console)
        for k in previous:
            for name, part in (("main", ""), ("dense", "dense")):
                probes = questions(
                    sample(base, split, part), where / k / part, where / tag / part
                )
                with (stage / f"{name}.{k}.tsv").open("w", encoding="ascii") as out:
                    n = publish(probes, index, k, source, out)
                print(
                    k,
                    tag,
                    name,
                    n,
                    index.lookups,
                    index.enumerated,
                    round(time.monotonic() - start, 2),
                    "s",
                    flush=True,
                )
        seal = manifest(stage)
        (stage / "issued.sha256").write_text(seal, encoding="ascii")
        if final.exists():
            if (
                manifest(final) != seal
                or (final / "issued.sha256").read_text(encoding="ascii") != seal
            ):
                raise ValueError("Different support on reread")
        else:
            stage.rename(final)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--tag", choices=TAGS, action="append")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use development on the rehearsal sample")
    corpus = home(pilot=args.pilot)
    program = compile_program("scale/write/support/lookup", corpus)
    for rung in args.tag or TAGS:
        issue(corpus, args.split, rung, program)
