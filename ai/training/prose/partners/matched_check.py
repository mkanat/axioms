"""Independently verify matched evidence, absent pairs and every exchanged ballot."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.partners.agreement import enough
from ai.training.prose.partners.audit import ballot
from ai.training.prose.partners.frames import frames, supported
from ai.training.prose.partners.matched import TRIALS, read
from ai.training.prose.partners.reader import Reader
from ai.training.prose.partners.records import panels

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.partners.frames import Row
    from ai.training.prose.partners.matched import Decision, Pair
    from ai.training.prose.partners.records import Panel


def verify(p: Panel, voters: list[int], expected: Decision) -> None:
    """Verify the first, same-column, same-article and later vote checks."""
    vote = ballot(p, voters, None)
    if (vote.size, vote.column, int(enough(vote))) != expected:
        raise ValueError(f"Unexpected exchanged ballot at {p.number}")


class Check:
    """Rebuild position frames from the same article samples in Python."""

    def __init__(self, base: Path) -> None:
        """Use the raw index to check absence of both predecessor pairs."""
        self.reader = Reader(base)
        self.letters = (base / "prose" / "train" / "letters").read_bytes()

    def examples(self, x: int, side: int, left: int) -> list[Row]:
        """Read the eligible article observations in the contributing half."""
        samples = self.reader.profiles.examples(x, side, {left})
        return list(samples.values())

    def control(self, x: int, y: int, left: int) -> None:
        """Inspect every posting for the two origins and their predecessor."""
        n = self.reader.counts
        if not self.letters[y] or y == x or n[y + 1] - n[y] != n[x + 1] - n[x]:
            raise ValueError("Unmatched last spelling")
        for v in (x, y):
            for pos in self.reader.positions[n[v] : n[v + 1]]:
                if self.reader.text[pos] != v or self.reader.text[pos - 1] == left:
                    raise ValueError("Invalid posting or previously observed pair")

    def check(self, p: Panel, data: Pair) -> None:
        """Test the matched counts, article exclusions and fresh-only fallback."""
        x, y = p.x, data.other
        self.control(x, y, p.left)
        follows = self.reader.profiles.follows
        origins = [[self.examples(k, h, p.left) for h in (0, 1)] for k in (x, y)]
        if any(len(a) != len(b) for a, b in zip(*origins, strict=True)):
            raise ValueError("Unequal article counts")
        fresh: list[int] = []
        all_votes: list[list[list[int]]] = [[[] for _ in range(6)] for _ in origins]
        for i, d in enumerate(p.donors):
            h = 1 - d.page % 2
            partner = self.examples(d.y, h, p.left)
            if min(len(partner), len(origins[0][h])) < 2:
                continue
            f = d.words[0]
            unseen = self.letters[f] and not any(follows.has(k, f) for k in (x, y))
            if unseen:
                fresh.append(i)
            a = frames(partner)
            b = frames([v for v in partner if v.right[0] != f])
            for prior, arms in zip(origins, all_votes, strict=True):
                one, twice = supported(a, frames(prior[h]))
                hidden = supported(b, frames([v for v in prior[h] if v.right[0] != f]))[
                    0
                ]
                for j, feature in enumerate((one, twice, hidden)):
                    if feature:
                        arms[j].append(i)
                        if unseen:
                            arms[j + 3].append(i)
        verify(p, fresh, data.fresh)
        for actual, wanted in zip(
            all_votes, (data.actual, data.alternative), strict=True
        ):
            for sites, decision in zip(actual, wanted, strict=True):
                verify(p, sites, decision)


def run(base: Path, split: str, stride: int) -> None:
    """Audit each sampled eligible opening and distinct control origin."""
    work = base / "prose" / "partners"
    checks = Check(base)
    n = observed = 0
    with (work / f"{split}.matched").open("rb") as stream:
        for p in panels(work, split):
            if p.one.width != 1:
                continue
            used: set[int] = set()
            for draw in range(TRIALS):
                info = read(stream, p, draw)
                if info.other:
                    if info.other in used or len(used) != draw:
                        raise ValueError("Repeated or skipped control origin")
                    used.add(info.other)
                    if n % stride == 0:
                        checks.check(p, info)
                        observed += 1
            n += 1
        if stream.read(1):
            raise ValueError("Extra control openings")
    print(f"Verified {observed} independent control ballots across {n} eligible cuts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--stride", type=int)
    args = parser.parse_args()
    base = ROOT / "prose" / "pilot" if args.pilot else ROOT
    run(base, args.split, args.stride or (1 if args.pilot else 1024))
