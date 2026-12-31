"""Find issued replies for which a newly eligible pair supplied a winning vote."""

from __future__ import annotations

import subprocess
from collections import Counter
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.discover.bridges import read
from ai.training.editions.discover.common import lines
from ai.training.editions.discover.multiple import distant
from ai.training.editions.unpaired.cohort import OUT, PILOT, TEST, reverse
from ai.training.editions.unpaired.controls import digest, load
from ai.training.editions.unpaired.write.run import FIELDS, HEADER
from ai.training.editions.unpaired.write.run import OUT as LEDGERS
from ai.training.editions.write.ledger import new_words
from ai.training.editions.write.run import END, WIDE

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.discover.bridges import Pairs
    from ai.training.editions.discover.common import Pair
    from ai.training.editions.unpaired.cohort import Words
    from ai.training.editions.unpaired.controls import Slot


def canonical(direction: str) -> str:
    """Locate the single discovery used in both orientations."""
    if direction in {*PILOT, *TEST}:
        return direction
    other = reverse(direction)
    if other in {*PILOT, *TEST}:
        return other
    raise ValueError(f"Unknown pair {direction}")


def compile_votes(out: Path) -> Path:
    """Build an independent enumeration of winning training positions."""
    command = out / "votes"
    subprocess.run(
        [
            "g++",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-std=c++20",
            Path(__file__).with_name("votes.cpp"),
            "-o",
            command,
        ],
        check=True,
    )
    return command


class Vote(NamedTuple):
    """A non-copying decision and all its witnesses in the writer's training file."""

    x: int
    y: int
    seen: int
    consumed: Words
    offered: Words
    total: int
    depth: int
    sites: tuple[tuple[int, int, int], ...]

    @classmethod
    def parse(cls, fields: list[str]) -> Vote:
        """Read a short winning list with exact within-passage positions."""
        x, y, seen, left, right, n, total, depth, triples = fields
        sites = tuple(
            (int(r), int(i), int(j))
            for r, i, j in (s.split(",") for s in triples.split())
        )
        if len(sites) != int(n):
            raise ValueError("Missing vote witness")
        return cls(
            int(x),
            int(y),
            int(seen),
            tuple(left.split()),
            tuple(right.split()),
            int(total),
            int(depth),
            sites,
        )


class Reply(NamedTuple):
    """Keep the response to an independent question and its shorter votes."""

    words: Words
    votes: list[Vote]


def recount(command: Path, training: Path, prompts: list[str]) -> list[Reply]:
    """Replay without keys, future words, other writers' decisions or placement."""
    replay = subprocess.run(
        [command, training],
        input="".join(prompt + "\n" for prompt in prompts),
        capture_output=True,
        encoding="utf-8",
        check=True,
    )
    result: list[Reply] = []
    for line in replay.stdout.splitlines():
        action, i, *fields = line.split("\t")
        if action == "reply" and int(i) == len(result):
            result.append(Reply(tuple(fields[0].split()), []))
        elif action == "vote" and int(i) == len(result) - 1:
            result[-1].votes.append(Vote.parse(fields))
        else:
            raise ValueError("Corrupt evidence stream")
    if len(result) != len(prompts):
        raise ValueError("Unanswered prompt")
    return result


class Request(NamedTuple):
    """One held-out gain or loss for descriptive investigation after scoring."""

    row: int
    k: int
    address: str
    source: Words
    target: Words
    clear: bool
    novel: bool
    first: Words
    second: Words
    full: bool

    @property
    def prompt(self) -> str:
        """Withhold every subsequent token in all interventions."""
        return " ".join(self.source) + "\t" + " ".join(self.target[: self.k])

    @property
    def reference(self) -> Words:
        """Use the corresponding complete passage as one possible wording."""
        end = (*self.target[self.k :], END)
        return end if self.full else end[:WIDE]

    def exact(self, answer: Words) -> bool:
        """Compare the same six positions or full ending throughout."""
        return (answer if self.full else answer[:WIDE]) == self.reference

    @property
    def kind(self) -> str:
        """Indicate which discovery led to exact agreement."""
        if self.exact(self.first) == self.exact(self.second):
            raise ValueError("Need a difference in correctness")
        return "gain" if self.exact(self.second) else "loss"

    def priority(self) -> tuple[bool, bool, bool, bool, bool, bytes]:
        """Put clear readings with new words and novel sixes first."""
        new = new_words(
            self.reference[:-1] if self.full else self.reference,
            self.source,
            self.target[: self.k],
        )
        return (
            not self.clear,
            not new,
            not self.full,
            len(new) < 2,
            not self.novel,
            digest(self.source, self.target[: self.k]),
        )


def readings(folder: Path) -> Iterator[tuple[str, Words, Words]]:
    """Restore addresses for explanation after scoring."""
    with (folder / "evaluation.tsv").open(encoding="utf-8") as f:
        for i, line in enumerate(f):
            row, book, chapter, verse, source, target = line.split("\t")
            if int(row) != i:
                raise ValueError("Wrong passage order")
            yield (
                f"{book} {chapter}:{verse}",
                tuple(source.split()),
                tuple(target.split()),
            )


def changes(direction: str) -> Iterator[tuple[str, str, str]]:
    """Read first and second ledgers in common prompt order."""
    with ExitStack() as files:
        locations = files.enter_context(
            (OUT / direction / "positions.tsv").open(encoding="utf-8")
        )
        ledgers = [
            files.enter_context(
                (LEDGERS / direction / f"{name}.tsv").open(encoding="utf-8")
            )
            for name in ("first", "second")
        ]
        for stream in ledgers:
            if next(stream) != HEADER:
                raise ValueError("Mismatched columns")
        yield from zip(locations, ledgers[0], ledgers[1], strict=True)


def changed(direction: str) -> Iterator[Request]:
    """Identify both directions of change on previously issued replies."""
    examples = list(readings(OUT / direction))
    for where, before, after in changes(direction):
        i, k, c, n = map(int, where.split())
        address, x, y = examples[i]
        if k + WIDE > len(y):
            continue
        a, b = (tuple(s.split("\t")[len(FIELDS)].split()) for s in (before, after))
        if a == b:
            continue
        for full in (True, False):
            if full and k not in {0, WIDE}:
                continue
            case = Request(i, k, address, x, y, bool(c), bool(n), a, b, full)
            if case.exact(a) != case.exact(b):
                yield case
                break


class Origin(NamedTuple):
    """A learned nonidentity whose absence makes this row pair ineligible."""

    pair: Slot
    link: Pair


def necessary(x: set[str], y: set[str], mapping: dict[str, str]) -> Pairs:
    """Check both distinct-origin requirements even ignoring order."""
    literal = x & y
    if len(literal) >= 2:
        return set()
    usable = {(u, mapping[u]) for u in x & mapping.keys() if mapping[u] in y}
    result: Pairs = set()
    for change in usable:
        rest = usable - {change}
        if min(len(literal | {e[side] for e in rest}) for side in range(2)) < 2:
            result.add(change)
    return result


def origins(align: Path) -> dict[Slot, list[Origin]]:
    """Find links enabling associations that the literal first pass missed."""
    a, b = (lines(align / f"{side}.txt", "full", 0) for side in ("left", "right"))
    x, y = (Counter(w for row in items for w in set(row)) for items in (a, b))
    rare = {w for w, f in (x | y).items() if f * 32 <= max(len(a), len(b))}
    links = dict(read(align / "edge.words"))
    added = set(load(align / "second.ids")) - set(load(align / "first.ids"))
    result: dict[Slot, list[Origin]] = {}
    for i, j in sorted(added):
        needed = necessary(set(a[i]) & rare, set(b[j]) & rare, links)
        if needed:
            result[(i, j)] = [Origin((i, j), p) for p in sorted(needed)]
    return result


@dataclass(frozen=True)
class Candidate:
    """An observed chain to check by withholding and restoring evidence."""

    request: Request
    vote: Vote
    train: int
    origin: Origin

    def priority(
        self,
    ) -> tuple[bool, bool, bool, bool, bool, bool, bool, bool, bool, bytes]:
        """Favor small votes and links about other words than the request."""
        v = self.vote
        r = self.request
        unrelated = set(self.origin.link).isdisjoint((*r.source, *r.target))
        lexical = any(w[0].isalnum() for w in v.offered[v.seen :])
        unique = len({i for i, _, _ in v.sites}) == len(v.sites)
        return (
            not lexical,
            not unique or len(v.sites) != 2,
            not unrelated,
            not distant(*self.origin.link),
            *r.priority(),
        )


def candidates(
    direction: str, command: Path, needed: dict[Slot, list[Origin]]
) -> dict[str, list[Candidate]]:
    """Screen issued gains and losses symmetrically for a suggestive link."""
    root = OUT / direction
    backwards = direction != canonical(direction)
    offered = load(root / "slots" / "second.ids")
    requests = sorted(changed(direction), key=Request.priority)
    replays = recount(
        command, root / "pairs" / "second.tsv", [r.prompt for r in requests]
    )
    found: dict[str, list[Candidate]] = {"gain": [], "loss": []}
    for request, reply in zip(requests, replays, strict=True):
        if request.second != reply.words:
            raise ValueError("Independent replay differs from recorded reply")
        old, new = request.first, request.second
        first_change = next(
            i for i, (u, v) in enumerate(zip(old, new, strict=False)) if u != v
        )
        for vote in reply.votes:
            pos = request.k + first_change
            if not vote.y + vote.seen <= pos < vote.y + len(vote.offered):
                continue
            for row, _, _ in vote.sites:
                i, j = offered[row]
                for source in needed.get((j, i) if backwards else (i, j), []):
                    found[request.kind].append(Candidate(request, vote, row, source))
    for subset in found.values():
        subset.sort(key=Candidate.priority)
    return found
