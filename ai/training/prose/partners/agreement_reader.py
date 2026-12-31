"""Read one arbitrary opening using a recurring first column across substitutions."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter
from typing import TYPE_CHECKING, override

from ai.training.completion.index import ROOT
from ai.training.prose.partners.agreement import METHODS
from ai.training.prose.partners.frames import frames
from ai.training.prose.partners.reader import Reader as BallotReader
from ai.training.prose.partners.reader import vote
from ai.training.prose.partners.records import LEDGER, Donor, integers

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ai.training.prose.literal.audit import Words


def majority(sites: list[Donor]) -> Words | None:
    """Check a majority with distinct origins before choosing the remaining tail."""
    if len(sites) < 2:
        return None
    first, count = Counter(d.words[0] for d in sites).most_common(1)[0]
    if 2 * count <= len(sites):
        return None
    voters = [d for d in sites if d.words[0] == first]
    if len({d.page for d in voters}) < 2 or len({d.y for d in voters}) < 2:
        return None
    return vote([d.words for d in voters], None)


class Reader(BallotReader):
    """Reconstruct donor lists directly from their sources in training."""

    def _sites(self, positions: list[int]) -> list[Donor]:
        """Skip a preceding Collection ending at End, retain an End after y."""
        donors = []
        for p in positions:
            y = self.text[p + 1]
            if not y:
                continue
            words = tuple(self.text[p + 2 : p + 8])
            if 0 in words:
                words = words[: words.index(0)]
            words += (0,) * (6 - len(words))
            donors.append(Donor(p + 1, self._page(p), y, words))
        return donors

    def _pick(
        self, sites: list[Donor], x: int, left: int, direct: Counter[int]
    ) -> Words | None:
        """Check all donors, then partners, then the familiar placements in the pool."""
        selected = majority(sites)
        if selected is not None:
            return selected
        rows = [list(self.profiles.examples(x, h, {left}).values()) for h in (0, 1)]
        anchors = [frames(items) for items in rows]
        across: list[Donor] = []
        known: list[Donor] = []
        for d in sites:
            h = 1 - d.page % 2
            other = list(self.profiles.examples(d.y, h, {left}).values())
            if min(len(other), len(rows[h])) < 2:
                continue
            if not anchors[h].keys().isdisjoint(frames(other)):
                across.append(d)
            if d.words[0] in direct:
                known.append(d)
        return majority(across) or majority(known)

    @override
    def proposals(self, prefix: Sequence[int]) -> dict[str, Words]:
        """Return the agreement answer, marking a new x,f only after choosing."""
        visible = tuple(prefix)
        if any(v <= 0 for v in visible):
            raise ValueError("Supply positive IDs from a single open paragraph")
        if len(visible) < 4 or max(visible[-4:]) >= self.vocab:
            return {}
        x = visible[-1]
        begin, end = self.profiles.follows.starts[x : x + 2]
        if begin == end or self._posts(visible[-2:]):
            return {}
        sites = self._sites(self._earlier(visible[:-1]))
        if len(sites) < 2:
            return {}
        direct = Counter(self.profiles.follows.words[begin:end])
        selected = self._pick(sites, x, visible[-2], direct)
        if selected is None or selected[0] == self._literal_first(x, direct):
            return {}
        out = {"agreement": selected}
        if selected[0] not in direct:
            out["unseen"] = selected
        return out

    @override
    def complete(self, prefix: Sequence[int]) -> Words | None:
        """Return a proposed change or None to retain one_col."""
        return self.proposals(prefix).get("agreement")


def replay(base: Path, split: str, stride: int, changes: int) -> None:
    """Compare individual prefix-only decisions to sparse ledgers including omissions."""
    work = base / "prose" / "partners"
    expected: dict[int, dict[str, Words]] = {}
    wanted: set[int] = set()
    for name in METHODS:
        data = (work / f"{split}.{name}").read_bytes()
        n = len(data) // LEDGER.size
        for i, rec in enumerate(LEDGER.iter_unpack(data)):
            expected.setdefault(rec[0], {})[name] = rec[1:]
            if i % max(1, n // changes) == 0:
                wanted.add(rec[0])
    reader = Reader(base)
    text = integers(base / "prose" / split / "text")
    starts = integers(base / "prose" / split / "starts")
    cuts = [p - i - 2 for i, p in enumerate(starts)]
    wanted.update(range(0, cuts[-1], stride))
    positives: Counter[str] = Counter()
    for cut in sorted(wanted):
        row = bisect_right(cuts, cut) - 1
        actual = reader.proposals(text[starts[row] : cut + row + 3])
        if actual != expected.get(cut, {}):
            raise ValueError(f"Direct reading differs on cut {cut}")
        positives.update(actual.keys())
    print(f"Verified {len(wanted)} reader openings with {dict(positives)} changes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--changes", type=int, default=256)
    parser.add_argument("--stride", type=int)
    args = parser.parse_args()
    base = ROOT / "prose" / "pilot" if args.pilot else ROOT
    replay(base, args.split, args.stride or (1 if args.pilot else 16384), args.changes)
