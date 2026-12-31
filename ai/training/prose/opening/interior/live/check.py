"""Check visible-prefix writing against frozen batch outputs without scoring again."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.prose.live.engine import short
from ai.training.prose.opening.interior.audit import ballots
from ai.training.prose.opening.interior.live.reader import RULES, Ballot, Interior
from ai.training.prose.opening.interior.live.view import trained
from ai.training.prose.opening.interior.mutual.columns.run import records
from ai.training.prose.opening.interior.mutual.run import OUT
from ai.training.prose.opening.interior.resolve.run import DEST
from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.ledger import WRITTEN, Text, mapped, numbers

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.live.names import Words

type Samples = dict[int, dict[str, Words]]


def overrides(path: Path, jobs: Samples, key: str) -> None:
    """Load only selected evidence records."""
    for row in WRITTEN.iter_unpack(mapped(path)):
        if row[0] in jobs:
            jobs[row[0]][key] = short(row[1:])


def sample(split: str, n: int) -> Samples:
    """Pick ordinary cuts, open ties and every length of outside agreement."""
    _, opening, original = directories("full")
    jobs: Samples = {j * n // 128: {} for j in range(128)}
    for j, row in enumerate(WRITTEN.iter_unpack(mapped(opening / f"{split}.primary"))):
        if j % 8191 == 0:
            jobs.setdefault(row[0], {})
    for j, b in enumerate(ballots(original / f"{split}.ballots")):
        if j % 991 == 0:
            jobs.setdefault(b.number, {})
    first: Counter[int] = Counter()
    extra = 0
    for t, c, votes in records(split):
        k = t.choices.outside
        wanted = first[k] < 16
        first[k] += 1
        if extra < 32 and c.maxima > 1:
            wanted = True
            extra += 1
        if wanted or c.number in jobs:
            row = jobs.setdefault(c.number, {})
            row["prefix"] = short(t.spellings()["prefix"])
            row["pair"] = short(votes["joint"])
    for name, path in (
        ("edge", opening / f"{split}.primary"),
        ("tie", original / f"{split}.tie"),
        ("keep", DEST / f"{split}.keep"),
        ("both_tie", DEST / f"{split}.both_tie"),
        ("common", OUT / f"{split}.common"),
    ):
        overrides(path, jobs, name)
    return jobs


class Audit:
    """Remap new spellings from the visible prompts into live IDs."""

    def __init__(self, reader: Interior, split: str) -> None:
        """Read prompt rows in the audit process only."""
        src, _, _ = directories("full")
        path = src / "prose" / split
        self.reader = reader
        self.data = Text(path)
        self.starts = [i - r - 2 for r, i in enumerate(self.data.starts)]
        self.one = numbers(src / "prose" / "literal" / f"{split}.one")
        self.new = (path / "new").read_text(encoding="utf-8").splitlines()
        self.counts: Counter[str] = Counter()

    def remap(self, x: Words) -> Words:
        """Retain spelling, including punctuation, while assigning unfamiliar IDs afresh."""
        names = self.reader.names
        return tuple(
            w if w < names.known else names.number(self.new[w - names.known]) for w in x
        )

    def check(self, i: int, replies: dict[str, Words]) -> None:
        """Submit a single opening and demand exact agreement at every returned word."""
        reader = self.reader
        row = bisect_right(self.starts, i) - 1
        cut = i - self.starts[row] + 1
        visible = tuple(self.data.row(row, cut))
        p = self.remap(visible)
        e = reader.inspect(p)
        if e.one != tuple(self.one[i * 8 : i * 8 + 8]):
            raise ValueError((i, "Different literal decision"))
        one = reader.literal(e, "one").reply
        self.counts["unknown"] += any(v >= reader.names.known for v in p)
        b = reader.offer(e)
        if isinstance(b, Ballot):
            self.counts["active"] += 1
            if e.one.flags & 1:
                self.counts["both"] += 1
                self.counts["unbounded"] += not e.witnesses
                if "pair" not in replies:
                    raise ValueError((i, "Double tie absent from batch comparison"))
        for rule in RULES:
            actual = reader.decide(e, rule)
            default = replies.get("both_tie") if rule in {"pair", "prefix"} else None
            requested = replies.get(rule, default)
            expected = one if requested is None else self.remap(requested)
            if actual.reply != expected:
                raise ValueError((i, rule, expected, actual))
            self.counts["compared"] += 1
            if actual.origin:
                reader.sources.locate(actual.origin)
                self.counts["sources"] += 1
        for at in reader.other.values():
            reader.sources.locate(at)
            self.counts["outside"] += 1
        reader.other.clear()


def check(split: str) -> None:
    """Replay a sample spanning active and unchanged opportunities."""
    with Interior(trained(), trace=True) as reader:
        audit = Audit(reader, split)
        jobs = sample(split, len(audit.one) // 8)
        for i, expected in sorted(jobs.items()):
            audit.check(i, expected)
        print(
            split,
            len(jobs),
            "visible submissions",
            audit.counts["compared"],
            "matched replies",
        )
        for name in ("active", "both", "unbounded", "unknown", "sources", "outside"):
            print(name, audit.counts[name])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    check(parser.parse_args().split)
