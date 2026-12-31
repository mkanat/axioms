"""Replay all unrestricted proposals, including refusals and one-word alignments."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.recurrence.ledger import records
from ai.training.recurrence.suffix.audit import fixed_outputs, one, origins, split
from ai.training.recurrence.suffix.write import INDEX, OUT

if TYPE_CHECKING:
    from ai.training.recurrence.suffix.audit import Words


class Expected(NamedTuple):
    """Predictions and counts for one suffix, retaining compact strings."""

    sites: int
    pages: int
    whole: str
    column: str


def collect(
    name: str,
) -> tuple[dict[Words, Expected], dict[Words, list[int]], set[int]]:
    """Group prefixes by shortest claimed failure on extending a matched suffix."""
    queries: dict[Words, Expected] = {}
    failed: dict[Words, list[int]] = defaultdict(list)
    abstain: set[int] = set()
    table = records(OUT / f"{name}.all.tsv")
    with (OUT / f"{name}.all.requests").open(encoding="ascii") as source:
        for line, row in zip(source, table, strict=True):
            data = split(line)
            n = int(row["width"])
            if (
                data[:2] != (int(row["row"]), int(row["cut"]))
                or len(data) != data[1] + 2
                or n > data[1]
            ):
                raise ValueError("Wrong prompt")
            if not n:
                if (
                    row["whole"]
                    or row["column"]
                    or int(row["sites"])
                    or int(row["pages"])
                ):
                    raise ValueError("Invalid abstention")
                abstain.add(data[-1])
                continue
            k = data[-n:]
            reply = Expected(
                int(row["sites"]), int(row["pages"]), row["whole"], row["column"]
            )
            if queries.setdefault(k, reply) != reply:
                raise ValueError("Inconsistent repeated answer")
            if n < data[1]:
                failed[k].append(data[-n - 1])
    return queries, failed, abstain


def check(t: Index, k: Words, answer: Expected, extra: list[int]) -> None:
    """Verify support, maximality and both winners using the independent lookup."""
    n = len(k)
    matches = origins(t, k)
    if answer.sites != len(matches):
        raise ValueError("Wrong occurrence count")
    pages: set[int] = set()
    longer: dict[int, set[int]] = {x: set() for x in extra}
    for p in matches:
        r = t.row(p)
        pages.add(r)
        earlier = t.text[p - n]
        if earlier in longer:
            longer[earlier].add(r)
    if (
        len(pages) != answer.pages
        or len(pages) < 3
        or any(len(a) >= 3 for a in longer.values())
    ):
        raise ValueError("Incorrect page support")
    del pages, longer
    replay = fixed_outputs(t, matches, one(t, matches, 1), answer.pages)
    if split(answer.whole) != replay.whole.value or split(answer.column) != tuple(
        x.value[0] for x in replay.column
    ):
        raise ValueError("Incorrect predictions")


def run(name: str) -> None:
    """Replay unrestricted controls without any post-cut text."""
    queries, failed, abstain = collect(name)
    total = sum(x.sites for x in queries.values())
    print(
        len(queries),
        "suffixes",
        total,
        "sites",
        len(abstain),
        "abstaining Masses",
        flush=True,
    )
    t = Index(INDEX)
    for x in abstain:
        if x < len(t.words) and len({t.row(p) for p in t.witnesses([x], 1)}) >= 3:
            raise ValueError("Incorrect abstention")
    checked = 0
    for i, (k, v) in enumerate(queries.items(), 1):
        check(t, k, v, failed.get(k, []))
        checked += v.sites
        if i % 100000 == 0 or v.sites > 5000000:
            print(i, checked, flush=True)
    print("Verified", checked, "sites")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
