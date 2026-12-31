"""Recover the pilot's changed-pair evidence from raw integer paragraphs."""

from __future__ import annotations

from collections import Counter
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.literal.audit import RECORD, Direct
from ai.training.prose.literal.check_scores import TIES, reply

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.literal.audit import Words

EVIDENCE = Struct("<14I")


class Counts(NamedTuple):
    """Count each candidate reply at one exact ending."""

    pages: int
    first: Counter[int]
    full: Counter[Words]


class Comparison:
    """Compare both replies at every shortening, including the original width."""

    def __init__(self, base: Path) -> None:
        """Construct the direct pilot index without using any physical postings."""
        self.direct = Direct.prepare(base)
        self.observations: dict[Words, Counts] = {}

    def observe(self, key: Words) -> Counts:
        """Tally all training words following this ending."""
        if key not in self.observations:
            d = self.direct
            sites = d.search(key)
            self.observations[key] = Counts(
                min(3, len({d.page[p] for p in sites})),
                Counter(d.text[p + 1] for p in sites),
                Counter(reply(d.text, p) for p in sites),
            )
        return self.observations[key]

    def compare(self, p: int, q: int, width: int, *, column: bool) -> Words:
        """Find the most specific alignment with unequal counts."""
        text = self.direct.text
        old, new = reply(text, p), reply(text, q)
        suffix = tuple(text[p + 1 - width : p + 1])
        observations = [self.observe(suffix[k:]) for k in range(width)]
        if column:
            scores = [(x.first[old[0]], x.first[new[0]]) for x in observations]
        else:
            scores = [(x.full[old], x.full[new]) for x in observations]
        i = next(i for i, (a, b) in enumerate(scores) if a != b)
        if not i or scores[i][0] >= scores[i][1]:
            raise ValueError(("Bad choice", suffix, p, q))
        return (
            width - i,
            scores[0][0],
            scores[i - 1][0],
            *scores[i],
            *scores[-1],
            observations[0].pages,
            observations[i].pages,
        )


def check(base: Path) -> None:
    """Check each ordered record and verify no changed pair was lost."""
    trial = Comparison(base)
    out = base / "prose" / "literal"
    data = [(out / f"dev.{key}").read_bytes() for key in ("one", "three")]
    ranks = (out / "dev.ties").read_bytes()
    table = (out / "dev.changes").read_bytes()
    n = 0
    for i, alternatives in enumerate(TIES.iter_unpack(ranks)):
        for j in range(4):
            original = RECORD.unpack_from(data[j // 2], i * RECORD.size)
            column = j % 2 == 0
            p = original[5 if column else 3]
            q = alternatives[3 * (j // 2) + int(column)]
            if p == q:
                continue
            w = original[0]
            record = (i, j, p, q, w, *trial.compare(p, q, w, column=column))
            observed = EVIDENCE.unpack_from(table, n * EVIDENCE.size)
            if observed != record:
                raise ValueError(("Different support counts", record, observed))
            n += 1
    if n * EVIDENCE.size != len(table):
        raise ValueError("Extra evidence")
    print(
        "Matched", n, "changed pairs and", len(trial.observations), "distinct endings"
    )


if __name__ == "__main__":
    check(ROOT / "prose" / "pilot")
