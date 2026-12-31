"""Ask every displacement question directly, then select from a complete ballot."""

from __future__ import annotations

import subprocess
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from ai.training.prose.free.echo.verify.offers import Offer, Rows, Words


EVIDENCE = ("seen", "any", "signed", "near", "halves", "span")
WRITERS = (
    "combined6",
    *EVIDENCE,
    "never",
    "literal",
    "observed",
    "moved",
    "origin",
    "copied",
)
LIMIT = 36


class Observed(NamedTuple):
    """Masks for the six and each triple, and a separate intact interval flag."""

    six: int
    left: int
    right: int
    same: int

    def permits(self, d: int) -> tuple[int, ...]:
        """Give answers in the order used in the decline log."""
        exact = 1 << d
        close = (exact * 2 + exact // 2) & ~1
        return (
            self.six & 1,
            int(bool(self.six & 0x7FFFFFFE)),
            int(bool(self.six & exact)),
            int(bool(self.six & close)),
            int(bool(self.left & self.right & exact)),
            self.same,
        )


def search(text: Path, intervals: set[Words]) -> dict[Words, Observed]:
    """Scan the training text once, including intervals in competing proposals."""
    if not intervals:
        return {}
    needed = sorted(intervals)
    lines = "".join(" ".join(map(str, q)) + "\n" for q in needed)
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "shifts"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-O3",
                Path(__file__).with_name("shifts.cpp"),
                "-o",
                path,
            ],
            check=True,
        )
        result = subprocess.run(
            [path, text], input=lines, text=True, stdout=subprocess.PIPE, check=True
        )
    return {
        q: Observed(*map(int, line.split()))
        for q, line in zip(needed, result.stdout.splitlines(), strict=True)
    }


def local(rows: Rows, interval: Words) -> Observed:
    """Find all starts in each supplied paragraph, then subtract the positions."""

    def mask(part: Words) -> int:
        bits = 0
        for row in rows:
            starts = [
                p
                for p, x in enumerate(row)
                if x == part[0] and row[p : p + len(part)] == part
            ]
            if starts:
                bits |= 1
            for i, j in combinations(starts, 2):
                if j - i <= 31:
                    bits |= 1 << (j - i)
        return bits

    same = any(
        row[i : i + len(interval)] == interval
        for row in rows
        for i in range(len(row) - len(interval) + 1)
    )
    return Observed(
        mask(interval[:6]), mask(interval[:3]), mask(interval[3:6]), int(same)
    )


class Match(NamedTuple):
    """A pair of occurrences, ending in the current offer."""

    start: int
    distance: int
    interval: Words


def pairs(written: Words, reply: Words) -> tuple[Match, ...]:
    """Find repeats by comparing every pair of sixes and excluding old ones."""
    draft = written + tuple(x for x in reply if x)
    parts = [draft[i : i + 6] for i in range(len(draft) - 5)]
    return tuple(
        sorted(
            Match(j, j - i, draft[i : j + 6])
            for i, j in combinations(range(len(parts)), 2)
            if j + 6 > len(written) and parts[i] == parts[j]
        )
    )


class Ballot(NamedTuple):
    """Keep candidate order, the actual new pairs and the preceding article answers."""

    choices: tuple[Offer, ...]
    repetitions: tuple[tuple[Match, ...], ...]
    supplied: dict[Words, Observed]

    def evidence(
        self, i: int, training: dict[Words, Observed]
    ) -> list[tuple[int, ...]]:
        """Check each witness separately in the two eligible sources."""
        return [
            (j, d, *training[span].permits(d), *self.supplied[span].permits(d))
            for j, d, span in self.repetitions[i]
        ]


class Verdict(NamedTuple):
    """A numbered winner and any first rejection."""

    winner: int
    cause: str = ""
    rejected: int = 0
    exhausted: int = 0


def choose(
    tag: str, b: Ballot, origins: frozenset[int], training: dict[Words, Observed]
) -> Verdict:
    """Select on the rejection vector computed for the complete list of offers."""

    def reject(i: int) -> str:
        o = b.choices[i]
        if tag == "combined6":
            return ""
        if tag == "never":
            return "never" if b.repetitions[i] else ""
        if tag in {*EVIDENCE, "literal"}:
            k = EVIDENCE.index("signed" if tag == "literal" else tag)
            if all(hit[2 + k] or hit[8 + k] for hit in b.evidence(i, training)):
                return ""
            return tag
        reasons = [o.uses] if o.uses else []
        if o.via == "confirmed" and o.origin > 0 and o.origin in origins:
            reasons.append("origin")
        if tag == "observed":
            return "+".join(reasons)
        return tag if tag in reasons else ""

    decisions = [reject(i) for i in range(len(b.choices))]
    cause = decisions[0]
    if not cause:
        return Verdict(0)
    if tag == "literal":
        if b.choices[-1].via == "short_one":
            return Verdict(len(b.choices) - 1, cause, 1)
        return Verdict(0, cause, 1, 1)
    if "" not in decisions:
        return Verdict(0, cause, len(decisions), 1)
    i = decisions.index("")
    return Verdict(i, cause, i)
