"""Use a familiar x z with the remaining five positions from a partner y f."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.partners.frames import Row, frames, supported
from ai.training.prose.partners.records import LEDGER, Followers, integers, panels

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.literal.audit import Words
    from ai.training.prose.partners.records import Panel

RULES = ("available", "aligned", "first_k", "mirror", "next", "both", "hidden")
HEADER = Struct(f"<{1 + 2 * len(RULES)}I")


class Candidate(NamedTuple):
    """A distinct observed z, plus evidence gathered away from x z and y f."""

    word: int
    uses: int
    position: int
    aligned: bool
    mirror: bool
    next_word: bool
    hidden: bool


def substitute(z: int, continuation: Words) -> Words:
    """Swap the first Mass, respecting End if it is transferred literally."""
    return (z, *continuation[1:]) if z else (0,) * 6


def select(forms: list[Candidate]) -> dict[str, list[Candidate]]:
    """Keep the donor fixed while changing which familiar alternatives qualify."""
    aligned = [z for z in forms if z.aligned]
    if not aligned:
        raise ValueError("Missing independently aligned z")
    return {
        "available": forms,
        "aligned": aligned,
        "first_k": sorted(forms, key=lambda z: z.position)[: len(aligned)],
        "mirror": [z for z in forms if z.mirror],
        "next": [z for z in forms if z.next_word],
        "both": [z for z in aligned if z.next_word],
        "hidden": [z for z in aligned if z.hidden],
    }


def top(forms: list[Candidate]) -> int:
    """Count all observed x z, breaking ties by earliest sampled x z."""
    return max(forms, key=lambda z: (z.uses, -z.position)).word


class Profiles:
    """Read only training observations and already completed ballots."""

    def __init__(self, work: Path) -> None:
        """Open the same capped article samples and full +1 table."""
        self.follows = Followers(work)
        self.offsets = integers(work / "profiles.starts")
        self.rows = integers(work / "profiles")
        self.pages = integers(work / "profiles.pages")

    def examples(self, word: int, side: int, skip: set[int]) -> dict[int, Row]:
        """Find positions in the opposite article half with allowed left contexts."""
        start = self.offsets[word] + side * self.offsets[-1]
        n = min(self.pages[2 * word + side], 32)
        result: dict[int, Row] = {}
        for i in range(5 * start, 5 * (start + n), 5):
            pos, a, b, c, d = self.rows[i : i + 5]
            if a not in skip:
                result[pos] = Row((a, b) if a else (0,), (c, d) if c else (0,))
        return result

    def alternatives(self, p: Panel) -> list[Candidate]:
        """Reconstruct all z options for the single winning donor y f g."""
        chosen = p.votes["reciprocal"].column
        if not chosen:
            raise ValueError("Need one positive transfer")
        d = p.donors[chosen - 1]
        side = 1 - d.page % 2
        f, g = d.words[:2]
        skip = {p.x, d.y}
        if self.follows.has(p.x, f):
            raise ValueError("The transferred follower was already observed")
        anchor = list(self.examples(f, side, skip).values())
        if len(anchor) < 2:
            raise ValueError("Insufficient independent f rows")
        a = frames(anchor)
        h = frames([r for r in anchor if r.right[0] != g])
        prior = self.measure(p, side)
        forms: list[Candidate] = []
        for z, (uses, earliest) in prior.items():
            rows = list(self.examples(z, side, skip).values())
            if len(rows) >= 2:
                forms.append(
                    Candidate(
                        z,
                        uses,
                        earliest,
                        supported(a, frames(rows))[1],
                        supported(a, frames(rows, flip=True))[1],
                        any(r.right[0] == g for r in rows),
                        supported(h, frames([r for r in rows if r.right[0] != g]))[1],
                    )
                )
        return forms

    def measure(self, p: Panel, side: int) -> dict[int, tuple[int, int]]:
        """Count all x z for sampled alternatives z, including repeated uses."""
        start, stop = self.follows.starts[p.x : p.x + 2]
        words = self.follows.words
        first: dict[int, int] = {}
        for pos, row in self.examples(p.x, side, {p.left}).items():
            z = row.right[0]
            if z:
                first[z] = min(pos, first.get(z, pos))
        result: dict[int, tuple[int, int]] = {}
        for z, pos in first.items():
            count = bisect_right(words, z, start, stop) - bisect_left(
                words, z, start, stop
            )
            if not count:
                raise ValueError("Missing sampled follower in complete table")
            result[z] = count, pos
        return result


def run(base: Path, split: str) -> None:
    """Write decisions with a separate compact ledger for the aligned rule."""
    work = base / "prose" / "partners"
    profiles = Profiles(work)
    with (
        (work / f"{split}.swaps").open("wb") as records,
        (work / f"{split}.exchange").open("wb") as ledger,
    ):
        for p in panels(work, split):
            if p.one.width != 1 or not p.votes["reciprocal"].column:
                continue
            sets = select(profiles.alternatives(p))
            counts = [len(sets[k]) for k in RULES]
            words = [top(sets[k]) if sets[k] else 0 for k in RULES]
            records.write(HEADER.pack(p.number, *counts, *words))
            reply = substitute(words[RULES.index("aligned")], p.choice("reciprocal"))
            ledger.write(LEDGER.pack(p.number, *reply))
        print(ledger.tell() // LEDGER.size, "exchanges")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
