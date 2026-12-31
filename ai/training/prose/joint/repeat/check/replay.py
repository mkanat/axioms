"""Rebuild every visible and generated pilot ballot, then isolate the writer."""

from __future__ import annotations

import subprocess
from collections import Counter
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.exchange.check.votes import propose
from ai.training.prose.joint.gap.check.replay import (
    EMPTY,
    PILOT,
    affordable,
    compile_cpp,
    decide,
)
from ai.training.prose.joint.gap.check.sample import table
from ai.training.prose.joint.recur.check.reader import Archive, confirmed

from .reader import decide_group

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.prose.joint.exchange.check.votes import Record
    from ai.training.prose.joint.gap.check.replay import Decision, Words

    from .reader import Result

HERE = Path(__file__).parent
ROOT = PILOT.parent / "joint" / "repeat"
WORK = ROOT / "check"
DECISION = "4I4H"
OUTPUT = Struct("<" + DECISION + "7I" + 3 * DECISION)
LEDGER = Struct("<12I" + DECISION + "7I" + 3 * DECISION)
NAMES = ("sample", "unknown", "generated")
COLUMNS = ("n", "previous", "searched", "linked", "other", "visits")


class Opening(NamedTuple):
    """A cut number, number of inserted words, population and visible prompt."""

    number: int
    extra: int
    flags: int
    q: Words


class Row(NamedTuple):
    """All reconstructed fields including the literal and last-free controls."""

    opening: Opening
    one: Decision
    pages: int
    final: Decision
    comparison: Result

    def fields(self) -> Words:
        """Serialize every stored field in its ledger order."""
        a, o = self.one, self.opening
        return (
            o.number,
            o.extra,
            o.flags,
            o.q[-1],
            a.length,
            a.n,
            self.pages,
            a.whole,
            a.votes,
            a.column,
            a.first_votes,
            a.flags,
            *self.final,
            *self.comparison.fields(),
        )


def inserted(
    source: Archive, origin: Opening, move: Record, tally: Counter[str]
) -> Opening:
    """Append the initial writer's words through the first marked placement."""
    y = source.text[move.site + 1 - move.d]
    proposal = source.reply(move.site)
    n = proposal.index(y) + 1
    x = origin.q[-move.d]
    if (
        not confirmed(move)
        or n != (move.mask & -move.mask).bit_length()
        or y != move.y
        or x != move.x
        or 0 in proposal[:n]
    ):
        raise ValueError("Unconfirmed first placement")
    supplied = (*proposal[: n - 1], x)
    if move.response(source)[:n] != supplied:
        raise ValueError("Inconsistent marked proposal")
    tally["first_mark"] += 1
    tally["earlier_literal_x"] += x in proposal[: n - 1]
    tally["inserted_words"] += n
    return Opening(origin.number, n, 4, origin.q + supplied)


def rebuild(
    source: Archive, opening: Opening, literal: tuple[Decision, int]
) -> tuple[Row, Record | None]:
    """Recount both one-difference and repeated placements without any answers."""
    one, n = literal
    q = opening.q
    width, _ = affordable(source, q, one.length)
    sites = source.align(q, width)
    final = [s for s in sites if s.distance == 1]
    depth = max((s.length for s in final), default=0)
    last = decide(source, [s for s in final if s.length == depth])
    _, whole = propose(source, opening.number, q, sites)
    found = decide_group(source, q, one.length)
    return Row(opening, one, n, last, found), whole


def rows(source: Archive, tally: Counter[str]) -> Iterator[Row]:
    """Read every pilot prefix and earliest confirmed whole transfer per page."""
    directory = PILOT / "prose" / "dev"
    starts, text = table(directory / "starts"), table(directory / "text")
    seen: set[int] = set()
    votes: dict[Words, tuple[Decision, int]] = {(): (EMPTY, 0)}
    for row, page in enumerate(table(directory / "pages")):
        start = starts[row]
        for p in range(start, starts[row + 1] - 1):
            q = tuple(text[start : p + 1])
            source.cache.clear()
            w, _ = source.literal(q, addresses=False)
            if bool(w) != (q[-1] < source.radix):
                raise ValueError("Invalid X vocabulary boundary")
            suffix = q[-w:] if w else ()
            if suffix not in votes:
                votes[suffix] = source.literal_ballot(suffix)
            origin = Opening(p - row - 2, 0, 1 if w else 3, q)
            result, move = rebuild(source, origin, votes[suffix])
            yield result
            if move is not None and confirmed(move) and page not in seen:
                seen.add(page)
                appended = inserted(source, origin, move, tally)
                yield rebuild(source, appended, source.literal_ballot(appended.q))[0]
    tally["distinct_literal_endings"] = len(votes) - 1


def count(tally: Counter[str], fields: Words) -> None:
    """Compute coverage directly from the reconstructed row fields."""
    for k, name in enumerate(NAMES):
        if fields[2] & (1 << k):
            tally[f"{name}.n"] += 1
            tally[f"{name}.previous"] += bool(fields[20])
            tally[f"{name}.searched"] += bool(fields[21])
            tally[f"{name}.linked"] += bool(fields[23])
            tally[f"{name}.other"] += bool(fields[43])
            tally[f"{name}.visits"] += fields[22]
            tally[f"{name}.accepted"] += bool(fields[25] and fields[26])
            tally[f"{name}.three_plus"] += fields[24] >= 3
            tally[f"{name}.length_over_32"] += fields[23] > 32
            tally[f"{name}.one_silent"] += bool(fields[23] and not fields[4])
            tally[f"{name}.both_silent"] += bool(
                fields[23] and not fields[4] and not fields[12]
            )


def coverage(tally: Counter[str], directory: Path) -> None:
    """Compare the complete coverage table."""
    lines: list[str] = ["\t".join(("population", *COLUMNS))]
    for name in NAMES:
        values = [str(tally[f"{name}.{c}"]) for c in COLUMNS]
        lines.append("\t".join((name, *values)))
    if (directory / "coverage").read_text(encoding="utf-8").splitlines() != lines:
        raise ValueError("Unexpected coverage counts")


def isolated(
    exe: Path, folder: Path, root: Path, questions: Iterable[tuple[Words, int]]
) -> bytes:
    """Run the actual C++ search using isolated prefixes and fake future words."""
    inputs, outputs = folder / "questions", folder / "outputs"
    with inputs.open("wb") as f:
        for q, w in questions:
            f.write(Struct(f"<{2 + len(q)}I").pack(w, len(q), *q))
    subprocess.run([exe, root, inputs, outputs], check=True)
    return outputs.read_bytes()


def replay(exe: Path, folder: Path) -> None:
    """Check every pilot row and compare results from an isolated C++ rerun."""
    directory = ROOT / "pilot"
    source = Archive(PILOT)
    tally: Counter[str] = Counter()
    actual = (directory / "ledger").read_bytes()

    def questions() -> Iterator[tuple[Words, int]]:
        for k, row in enumerate(rows(source, tally)):
            want = row.fields()
            found = LEDGER.unpack_from(actual, k * LEDGER.size)
            if found != want:
                raise ValueError(f"Mismatch at {k} {want} vs {found}")
            count(tally, want)
            tally["replayed"] += 1
            yield row.opening.q, row.one.length

    results = isolated(exe, folder, PILOT, questions())
    if len(actual) != LEDGER.size * tally["replayed"]:
        raise ValueError("Extra ledger records")
    for line, output in zip(
        LEDGER.iter_unpack(actual), OUTPUT.iter_unpack(results), strict=True
    ):
        if line[12:] != output:
            raise ValueError(f"Isolated prefix mismatch for {line[:4]}")
        tally["isolated"] += 1
    coverage(tally, directory)
    for key, n in sorted(tally.items()):
        print(key, n)


def run() -> None:
    """Compile the narrow C++ probe and keep all scratch data local."""
    WORK.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=WORK) as temp:
        exe = Path(temp) / "query"
        compile_cpp(HERE / "probe.cpp", exe)
        replay(exe, Path(temp))


if __name__ == "__main__":
    run()
