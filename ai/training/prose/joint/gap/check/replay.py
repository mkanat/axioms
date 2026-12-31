"""Rebuild every single-difference pilot decision from the two plain text files."""

from __future__ import annotations

import subprocess
from collections import Counter
from dataclasses import dataclass, field
from itertools import combinations
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple, Protocol

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

HERE = Path(__file__).parent
PILOT = Path("tmp/symbols/prose/pilot")
GAP = PILOT.parent / "joint" / "gap"
SCRATCH = GAP / "check"
LIMIT = 1024
LONGEST = 32
INFO = Struct("<8I")
SITE = Struct("<3I")
HEADER = Struct("<2I")
DECISION = Struct("<4I4H")
METHODS = ("outer", "inner", "final", "joint", "nearest")
type Words = tuple[int, ...]
type Index = dict[Words, list[int]]


class Anchor(NamedTuple):
    """Half-open interval within the visible ending and its number of uses."""

    left: int
    stop: int
    n: int

    def excludes(self, index: int) -> bool:
        """Return True if this anchor survives a change at index."""
        return not self.left <= index < self.stop


class Site(NamedTuple):
    """The last visible position of a training row and its shared geometry."""

    p: int
    length: int
    distance: int


class Decision(NamedTuple):
    """Winning positions, support counts and three tie bits."""

    length: int
    distance: int
    column: int
    whole: int
    n: int
    first_votes: int
    votes: int
    flags: int


EMPTY = Decision(0, 0, 0, 0, 0, 0, 0, 0)


def read(path: Path) -> Iterator[tuple[str, ...]]:
    """Keep case-folded Masses in their original paragraph order."""
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            yield tuple(line.casefold().split())


class Evidence(Protocol):
    """The two operations shared by the pilot and larger audit."""

    def anchors(self, q: Words) -> list[Anchor]:
        """Count every interval used in the disjoint search."""
        ...

    def reply(self, p: int) -> Words:
        """Read a training continuation at an actual absolute address."""
        ...


class Training:
    """Rebuild one-, two- and three-position tables directly from the rows."""

    def __init__(self, rows: Iterable[tuple[str, ...]]) -> None:
        """Record all end addresses for each continuous Collection."""
        self.ids: dict[str, int] = {}
        words = [0, 0]
        self.index: Index = {}
        for row in rows:
            start = len(words)
            for symbol in self.encode(row):
                words.append(symbol)
                for n in range(1, min(3, len(words) - start) + 1):
                    self.index.setdefault(tuple(words[-n:]), []).append(len(words) - 1)
            words.append(0)
        self.text = tuple(words)

    def encode(self, row: tuple[str, ...]) -> Words:
        """Allocate identifiers for every spelling including unseen ones."""
        return tuple(self.ids.setdefault(w, len(self.ids) + 1) for w in row)

    def extend(self, q: Words, end: int, size: int) -> int:
        """Walk back from the aligned interval until disagreement or Start."""
        while size < len(q) and self.text[end - size] == q[-size - 1]:
            size += 1
        return size

    def width(self, q: Words) -> int:
        """Find the literal width by enumerating every longest short witness."""
        for n in range(min(len(q), 3), 0, -1):
            if suffix := self.index.get(q[-n:]):
                if n < 3 or n == len(q):
                    return n
                return max(self.extend(q, p, n) for p in suffix)
        return 0

    def anchors(self, q: Words) -> list[Anchor]:
        """Enumerate all positions and lengths including absent Collections."""
        return [
            Anchor(i, j, len(self.index.get(q[i:j], [])))
            for i in range(len(q))
            for j in range(i + 1, min(len(q), i + 3) + 1)
        ]

    def sites(self, q: Words, length: int) -> list[Site]:
        """Seek each possible different position independently of the chosen pair."""
        if not length:
            return []
        visible = q[-length:]
        anchors = sorted(self.anchors(visible), key=lambda a: a.n)
        found = []
        for i in range(length):
            # A legal placement with the one difference here must preserve
            # every such anchor. Look up the least frequent untouched one.
            chosen = next(a for a in anchors if a.excludes(i))
            before, after = visible[:i], visible[i + 1 :]
            key = visible[chosen.left : chosen.stop]
            for p in self.index.get(key, []):
                start = p + 1 - chosen.stop
                end = start + length
                if start < 2 or end >= len(self.text):
                    continue
                at = start + i
                if (
                    self.text[at]
                    and self.text[at] != visible[i]
                    and self.text[start:at] == before
                    and self.text[at + 1 : end] == after
                ):
                    found.append(
                        Site(end - 1, self.extend(q, end - 1, length), length - i)
                    )
        return sorted(found)

    def reply(self, p: int) -> Words:
        """Read up to six Masses through End and pad the reply."""
        words = self.text[p + 1 : p + 7]
        if 0 in words:
            words = words[: words.index(0)]
        return words + (0,) * (6 - len(words))


def minimum(anchors: list[Anchor]) -> int:
    """Compare every pair of intervals occupying disjoint positions."""
    return min(a.n + b.n for a, b in combinations(anchors, 2) if a.stop <= b.left)


def affordable(train: Evidence, q: Words, width: int) -> tuple[int, int]:
    """Check exact minimum costs at each length until one is affordable."""
    for n in range(width + 2, min(len(q), LONGEST) + 1):
        cost = minimum(train.anchors(q[-n:]))
        if cost <= LIMIT:
            return n, cost
    return 0, 0


def majority[T](options: list[T]) -> tuple[T, int, bool]:
    """Resolve ties by order of appearance in the physical training text."""
    result = Counter(options).most_common(2)
    winner, votes = result[0]
    return winner, votes, len(result) == 2 and result[1][1] == votes


def decide(train: Evidence, sites: list[Site]) -> Decision:
    """Tally whole replies and then each successive column by direct filtering."""
    if not sites:
        return EMPTY
    words = [train.reply(s.p) for s in sites]
    winner, votes, tied = majority(words)
    whole = sites[words.index(winner)].p
    ids = list(range(len(sites)))
    first, flags = 0, int(tied)
    for j in range(6):
        word, count, tie = majority([words[i][j] for i in ids])
        if tie:
            flags |= 2
        if j == 0:
            first = count
            flags |= 4 * tie
        ids = [i for i in ids if words[i][j] == word]
        if not word or len(ids) == 1:
            break
    column = sites[ids[0]].p
    offsets = {s.distance for s in sites}
    d = next(iter(offsets)) if len(offsets) == 1 else 0
    return Decision(sites[0].length, d, column, whole, len(sites), first, votes, flags)


def ballots(train: Evidence, sites: list[Site], width: int) -> Iterator[Decision]:
    """Form five cohorts by distance, then retain their longest sites."""
    pool = [s for s in sites if s.distance > 1]
    groups = [
        [s for s in pool if s.distance == width + 1],
        [s for s in pool if s.distance <= width],
        [s for s in sites if s.distance == 1],
        pool,
        pool,
    ]
    for label, group in zip(METHODS, groups, strict=True):
        length = max((s.length for s in group), default=0)
        keep = [s for s in group if s.length == length]
        if label == "nearest":
            d = max((s.distance for s in keep), default=0)
            keep = [s for s in keep if s.distance == d]
        yield decide(train, keep)


def compile_cpp(source: Path, exe: Path) -> None:
    """Build a fresh C++20 program in a private directory."""
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-pthread",
            "-Wall",
            "-Wextra",
            "-Werror",
            source,
            "-o",
            exe,
        ],
        check=True,
    )


def capture() -> bytes:
    """Run the C++ candidate exporter only on the pilot input tables."""
    SCRATCH.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=SCRATCH) as temp:
        exe, stream = Path(temp) / "program", Path(temp) / "records"
        compile_cpp(HERE / "capture.cpp", exe)
        subprocess.run([exe, PILOT, stream], check=True)
        return stream.read_bytes()


@dataclass
class Audit:
    """Check every serialized field, including suppressed and empty decisions."""

    captured: bytes
    widths: bytes
    forecasts: bytes
    counts: Counter[str] = field(default_factory=Counter)
    at: int = 0
    record: int = 0

    def check_sites(
        self, train: Training, q: Words, width: int, sites: list[Site]
    ) -> None:
        """Require exact candidate membership and disjoint optimal anchors."""
        i = self.counts["cuts"]
        n, cost = affordable(train, q, width)
        seen, lower, a, aw, b, bw, total, size = INFO.unpack_from(
            self.captured, self.at
        )
        self.at += INFO.size
        if (width, n, cost, n) != (seen, lower, total, self.widths[i]):
            raise ValueError(f"Wrong plan at cut {i}")
        if n:
            anchors = train.anchors(q[-n:])
            ends = [
                Anchor(
                    n + 1 - d - w,
                    n + 1 - d,
                    len(train.index.get(q[-d - w + 1 : len(q) - d + 1], [])),
                )
                for d, w in ((a, aw), (b, bw))
            ]
            if (
                not all(x in anchors for x in ends)
                or ends[1].stop > ends[0].left
                or sum(x.n for x in ends) != cost
            ):
                raise ValueError(f"Wrong projected intervals at cut {i}")
            self.counts["searched"] += 1
            self.counts["visited"] += cost
            self.counts["expanded"] += n > width + 2
            self.counts["overlap"] += sum(
                all(x.excludes(n - s.distance) for x in ends) for s in sites
            )
        captured = []
        for _ in range(size):
            captured.append(Site(*SITE.unpack_from(self.captured, self.at)))
            self.at += SITE.size
        if sites != sorted(captured) or len({s.p for s in sites}) != len(sites):
            raise ValueError(f"Duplicate, missing or extra candidates at cut {i}")

    def check_ballots(
        self, train: Training, sites: list[Site], width: int, i: int
    ) -> None:
        """Check every elected occurrence including ties, zero and abstention."""
        if HEADER.unpack_from(self.forecasts, self.record) != (i, self.widths[i]):
            raise ValueError(f"Different request or lower bound at cut {i}")
        self.record += HEADER.size
        for label, choice in zip(METHODS, ballots(train, sites, width), strict=True):
            actual = DECISION.unpack_from(self.forecasts, self.record)
            self.record += DECISION.size
            if actual != choice:
                raise ValueError(f"{i} {label}: expected {choice}, found {actual}")
            if choice.n:
                self.counts[label] += 1
                self.counts["whole_end"] += not train.text[choice.whole + 1]
                self.counts["column_end"] += not train.text[choice.column + 1]
                self.counts["mixed_offsets"] += not choice.distance
                self.counts["whole_tie"] += choice.flags & 1
                self.counts["any_column_tie"] += bool(choice.flags & 2)
                self.counts["first_column_tie"] += bool(choice.flags & 4)

    def verify(self, train: Training, q: Words) -> None:
        """Compare the retained sites with direct, independent placements."""
        width = train.width(q)
        i = self.counts["cuts"]
        sites = train.sites(q, self.widths[i])
        self.check_sites(train, q, width, sites)
        if sites:
            self.check_ballots(train, sites, width, i)
            self.counts["issued"] += 1
            self.counts["sites"] += len(sites)
            self.counts["beyond_32"] += sum(s.length > LONGEST for s in sites)
        self.counts["cuts"] += 1

    def report(self) -> None:
        """Check for trailing or missing records and report audit coverage."""
        if (
            self.at != len(self.captured)
            or self.record != len(self.forecasts)
            or self.counts["cuts"] != len(self.widths)
        ):
            raise ValueError("Incomplete comparison")
        for key, n in sorted(self.counts.items()):
            print(key, n)


def replay() -> None:
    """Recompute every pilot cut from case-preserving paragraph files."""
    source = PILOT / "links"
    records = GAP / "pilot"
    train = Training(read(source / "train.txt"))
    audit = Audit(
        capture(),
        (records / "widths").read_bytes(),
        (records / "forecasts").read_bytes(),
    )
    for row in read(source / "dev.txt"):
        q = train.encode(row)
        for cut in range(1, len(q) + 1):
            audit.verify(train, q[:cut])
    audit.report()


if __name__ == "__main__":
    replay()
