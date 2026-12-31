"""Score the proposals and verify initial choices against the literal ledgers."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from mmap import ACCESS_READ, mmap
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Words = tuple[int, ...]
type Key = tuple[str, str, str, str]
MISSING = (1 << 32) - 1
RECORD = Struct("<90I")
OPTIONS = ("one", "three", "sites", "same_width", "joint")


def numbers(path: Path) -> memoryview[int]:
    """Read a large shared table without a private copy."""
    with path.open("rb") as stream:
        return memoryview(mmap(stream.fileno(), 0, access=ACCESS_READ)).cast("I")


def reply(data: memoryview[int], p: int) -> Words:
    """Take six positions including an earlier End and zero padding."""
    if not p:
        return (MISSING,) * 6
    words = tuple(data[p + 1 : p + 7])
    if 0 in words:
        i = words.index(0)
        return (*words[:i], *((0,) * (6 - i)))
    return words


class Step(NamedTuple):
    """One committed word and subsequent widths."""

    mass: int
    held: int
    w1: int
    w3: int


class Claim(NamedTuple):
    """A pair of complete decisions and two reissued sequences."""

    i: int
    w1: int
    w3: int
    widths: Words
    next_word: Words
    whole: tuple[Words, ...]
    trace: tuple[tuple[Step, ...], ...]

    @classmethod
    def unpack(cls, data: Words) -> Claim:
        """Decode the record emitted by issue.cpp."""
        steps = tuple(Step(*data[j : j + 4]) for j in range(42, 90, 4))
        return cls(
            data[0],
            data[1],
            data[2],
            data[3:7],
            data[7:12],
            tuple(data[j : j + 6] for j in range(12, 42, 6)),
            (steps[:6], steps[6:]),
        )


def claims(path: Path) -> Iterator[Claim]:
    """Read issued decisions in their original order."""
    for data in RECORD.iter_unpack(path.read_bytes()):
        yield Claim.unpack(data)


def visible(starts: memoryview[int], claim: Claim, row: int) -> tuple[int, int]:
    """Locate the last visible token and its paragraph."""
    while claim.i + row + 3 >= starts[row + 1]:
        row += 1
    return row, claim.i + row + 2


def committed(steps: tuple[Step, ...]) -> Words:
    """Stop at End and keep any silence distinct from End."""
    words = tuple(step.mass for step in steps)
    if 0 in words:
        k = words.index(0)
        return (*words[:k], *((0,) * (6 - k)))
    return words


@dataclass
class Pair:
    """Paired counts in one group of sampled openings."""

    n: int = 0
    changed: int = 0
    silent: int = 0
    hits: int = 0
    base: int = 0
    wins: int = 0
    losses: int = 0
    pages: Counter[int] = field(default_factory=Counter)

    def add(self, trial: Words, reference: Words, target: Words, page: int) -> None:
        """Score each opening once, including a miss for silence."""
        ours, theirs = trial == target, reference == target
        self.n += 1
        self.changed += trial != reference
        self.silent += MISSING in trial
        self.hits += ours
        self.base += theirs
        self.wins += ours and not theirs
        self.losses += theirs and not ours
        self.pages[page] += ours - theirs

    def counts(self) -> Words:
        """Include distinct articles and article directions."""
        return (
            self.n,
            self.changed,
            self.silent,
            self.hits,
            self.base,
            self.wins,
            self.losses,
            len(self.pages),
            sum(n > 0 for n in self.pages.values()),
            sum(n < 0 for n in self.pages.values()),
        )


@dataclass
class Summary:
    """Separate ordinary, clear-screen and release-amount counts."""

    pairs: dict[Key, Pair] = field(default_factory=lambda: defaultdict(Pair))
    trajectories: Counter[tuple[str, str, int, int, int, int]] = field(
        default_factory=Counter
    )

    def score(self, claim: Claim, target: Words, page: int, *, clear: bool) -> None:
        """Paired trials for the two ballots and reissued words."""

        def compare(
            task: str,
            method: str,
            trial: Words,
            reference: tuple[str, Words],
            *,
            released: int | None = None,
        ) -> None:
            other, base = reference
            truth = target[:1] if task == "next" else target
            groups = ["all"]
            if clear:
                groups.append("clear")
            if released is not None:
                groups.append(
                    f"release{min(released, 3)}" if released >= 0 else "silence"
                )
            for group in groups:
                self.pairs[(task, method, other, group)].add(trial, base, truth, page)

        for arm, variants in enumerate(
            (tuple((v,) for v in claim.next_word), claim.whole)
        ):
            tasks = ["next"] if not arm else ["through"]
            if arm and 0 not in target:
                tasks.append("six")
            width = claim.widths[2 * arm + 1]
            lost = claim.w3 - width if width else -1
            for task in tasks:
                for i, name in enumerate(OPTIONS):
                    if i != 1:
                        compare(
                            task,
                            name,
                            variants[i],
                            ("three", variants[1]),
                            released=lost if i == 4 else None,
                        )
                for limit, name in (
                    (0, "hold"),
                    (1, "release_one"),
                    (claim.w3, "fallback"),
                ):
                    choice = variants[4] if 0 <= lost <= limit else variants[1]
                    compare(task, name, choice, ("three", variants[1]))
                for i in (0, 2, 3):
                    compare(task, "joint", variants[4], (OPTIONS[i], variants[i]))

        ordinary, extended = (committed(steps) for steps in claim.trace)
        for task in ("through", "six"):
            if task == "six" and 0 in target:
                continue
            compare(task, "joint_1", extended, ("three_1", ordinary))
            compare(task, "joint_1", extended, ("joint", claim.whole[4]))
            compare(task, "three_1", ordinary, ("three", claim.whole[1]))

        self.generated(claim, target)

    def generated(self, claim: Claim, target: Words) -> None:
        """Track the first disappearance of supporting sites and articles."""
        for name, trace in zip(("three_1", "joint_1"), claim.trace, strict=True):
            written = committed(trace)
            if 0 in written or MISSING in written:
                continue

            def first_loss(trace: tuple[Step, ...], k: int) -> int:
                return next(
                    (j for j, step in enumerate(trace, 1) if step[k] < claim.w3 + j), 7
                )

            one = trace[-1].w1
            kind = (
                "retained"
                if one >= claim.w3 + 6
                else "shorter"
                if one > 6
                else "alone"
                if one == 6
                else "new"
            )
            released = claim.w3 + 6 - trace[-1].w3
            if name == "joint_1":
                widths = (claim.w3, *(step.w3 for step in trace[:-1]))
                if released != sum(
                    w - step.held for w, step in zip(widths, trace, strict=True)
                ):
                    raise ValueError("Losses do not telescope")
            self.trajectories[
                (
                    name,
                    kind,
                    first_loss(trace, 2),
                    first_loss(trace, 3),
                    released,
                    int(written == target),
                )
            ] += 1

    def save(self, out: Path) -> None:
        """Publish compact count tables without copying source text."""
        with (out / "sample.tsv").open("w", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(
                [
                    "task",
                    "method",
                    "baseline",
                    "group",
                    "n",
                    "changed",
                    "silent",
                    "hits",
                    "base",
                    "wins",
                    "losses",
                    "pages",
                    "ahead",
                    "behind",
                ]
            )
            for key, item in sorted(self.pairs.items()):
                writer.writerow((*key, *item.counts()))
        with (out / "generated.tsv").open("w", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(
                ["method", "kind", "last_site", "three_pages", "loss", "exact", "n"]
            )
            for key, n in sorted(self.trajectories.items()):
                writer.writerow((*key, n))


def score(base: Path, split: str, out: Path, *, pilot: bool) -> None:
    """Check the request selection and earlier reference ballots, then score."""
    source = base / "prose"
    text, starts, pages = (
        numbers(source / split / name) for name in ("text", "starts", "pages")
    )
    screens = numbers(source / "overlap" / f"{split}.rows")
    records = [numbers(source / "literal" / f"{split}.{name}") for name in OPTIONS[:2]]
    train = numbers(base / "links" / "index" / "text")
    expected = (
        i
        for i in range(len(text) - len(pages) - 2)
        if pilot or i * 11400714819323198485 % (1 << 64) < (1 << 54)
    )
    summary = Summary()
    row = 0
    for number, claim in zip(expected, claims(out / "claims"), strict=True):
        if number != claim.i:
            raise ValueError("Wrong opening")
        row, p = visible(starts, claim, row)
        for j, source_votes in enumerate(records):
            i = 8 * number
            whole = reply(train, source_votes[i + 3])
            col = source_votes[i + 5]
            word = train[col + 1] if col else MISSING
            if (
                (claim.w1, claim.w3)[j] != source_votes[i]
                or claim.whole[j] != whole
                or claim.next_word[j] != word
            ):
                raise ValueError(f"Ordinary ballot differs at {number}")
        summary.score(
            claim,
            reply(text, p),
            pages[row],
            clear=not any(screens[2 * row : 2 * row + 2]),
        )
    summary.save(out)
