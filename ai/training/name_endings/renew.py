"""Move the origin when the first predicted words agree with a proposed name."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.name_endings.after_name import External, prompts
from ai.training.name_endings.forms import OUT, SOURCE, read
from ai.training.name_endings.gaps import load
from ai.training.name_endings.prompts import MAX_SIZE
from ai.training.name_endings.run import WIDTH, branch, cues, matches
from ai.training.name_endings.successor import RULES, score

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.name_endings.after_name import Other, Query
    from ai.training.name_endings.gaps import Span

COMPARISON = ("raw", "edge", "other", "any", "last")


class Trail:
    """Retain enough positions to resume the ordinary continuation."""

    def __init__(self, index: Index, records: list[Other], width: int) -> None:
        """Read extending positions only in training."""
        self.index = index
        self.records = records
        self.trails = [
            tuple(index.text[r.at + 1 : min(r.at + 1 + width, index.starts[r.row + 1])])
            for r in records
        ]

    def extend(self, context: Span) -> Span:
        """Vote from the same visible information after moving the origin."""
        prior = cues(self.index, context)
        left = context[-WIDTH:][::-1]
        levels = [
            matches(left, row.left)[1] + len(prior.intersection(row.earlier))
            for row in self.records
        ]
        return branch(list(zip(self.trails, levels, strict=True)), binary=False)


def agree(name: Span, raw: Span) -> bool:
    """Move only if both votes asked for the exact same nonempty addition."""
    return len(name) > 1 and raw[: len(name) - 1] == name[1:]


def initial(
    index: Index, split: str, cap: int
) -> tuple[list[list[Span]], dict[int, dict[Span, list[Query]]]]:
    """Use only earlier predictions, grouping shared origins."""
    groups: dict[int, dict[Span, list[Query]]] = defaultdict(dict)
    results = []
    with (OUT / f"{split}-{cap}.end").open(encoding="utf-8") as original:
        for (name, query), line in zip(
            prompts(index, split, cap), original, strict=True
        ):
            row = line.rstrip("\n").split("\t")
            base = tuple(map(int, row[RULES.index("raw")].split()))
            prior = tuple(map(int, row[RULES.index("edge")].split()))
            values = [base] * len(COMPARISON)
            if agree(name, base):
                groups[name[0]].setdefault(name, []).append(query)
                values[1] = prior
            results.append(values)
    return results, groups


def write(index: Index, forms: Sequence[int], split: str, cap: int) -> None:
    """Generate all six positions or stop at End, whichever comes first."""
    output, groups = initial(index, split, cap)
    more = External(index, forms, load(index, OUT, 16), cap)
    whole = External(index, forms, more.gaps, cap)
    for n, (head, per_name) in enumerate(groups.items(), 1):
        more.exclude(head)
        for name, queries in per_name.items():
            width = MAX_SIZE + 1 - len(name)
            # Use exactly the same whole-name sample before and after exclusion.
            sample = whole.rows(name)
            other = [r for r in sample if r.row not in more.excluded]
            options = (
                Trail(index, other, width),
                Trail(index, sample, width),
                Trail(index, more.rows(name[-1:]), width),
            )
            for query in queries:
                for j, source in enumerate(options, 2):
                    if source.records:
                        left = query.earlier if j < 4 else query.earlier + name[:-1]
                        output[query.key][j] = name[1:] + source.extend(left)
        if n % 1000 == 0:
            print(n, len(groups), flush=True)
    with (OUT / f"{split}-{cap}.new").open("w", encoding="utf-8") as stream:
        for result in output:
            stream.write("\t".join(" ".join(map(str, x)) for x in result) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--limit", type=int, default=2048)
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    book = Index(SOURCE / "index")
    if args.score:
        score(book, args.split, args.limit, modes=COMPARISON, extension="new")
    else:
        with read(OUT / "forms") as mask:
            write(book, memoryview(mask), args.split, args.limit)
