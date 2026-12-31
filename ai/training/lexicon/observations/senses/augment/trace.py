"""Trace all highlighted examples that changed top-five credit in the main test."""

from __future__ import annotations

import struct
from collections import Counter
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple
from urllib.parse import quote

from ai.training.corpus.entries.markup.uses import OUTPUT
from ai.training.corpus.entries.prepare import DEST
from ai.training.lexicon.observations.senses.augment.score import (
    inventory,
    leaders,
    prompts,
)
from ai.training.lexicon.observations.senses.fresh import AUGMENT, sites
from ai.training.lexicon.observations.senses.screen import INDEX

if TYPE_CHECKING:
    from collections.abc import Iterator


class Change(NamedTuple):
    """One altered recovery and the largest opposite change of tie credit."""

    index: int
    target: int
    other: int
    increase: Fraction


def changes() -> Iterator[Change]:
    """Report every changed case. Choose a counterpart by numeric ID at a tie."""
    for _, batch in prompts(inventory(), 0):
        for case, items in batch:
            if case.panel != "head":
                continue
            before = leaders(items["literal"], 5)
            after = leaders(items["partner"], 5)
            delta = {
                c: after.get(c, Fraction()) - before.get(c, Fraction())
                for c in before.keys() | after.keys()
            }
            if gain := delta.get(case.answer):
                counter = min(
                    c
                    for c, d in delta.items()
                    if gain * d == min(gain * x for x in delta.values())
                )
                yield Change(case.index, case.answer, counter, gain)


class Visible(NamedTuple):
    """The two original words and the earlier Frame nominees."""

    origin: int
    previous: int
    partners: list[int]


def questions(choices: list[Change]) -> dict[int, Visible]:
    """Recover the exact anonymous requests for the reported comparisons."""
    ids = {x.index for x in choices}
    out: dict[int, Visible] = {}
    with (AUGMENT / "prompts.tsv").open(encoding="ascii") as f:
        for row in f:
            x, prev, i, n, *others = map(int, row.split())
            if i in ids:
                out[i] = Visible(x, prev, others[:n])
    return out


def source() -> dict[tuple[int, int, int], tuple[int, int]]:
    """Keep a source revision and line for each literal marker when available."""
    out = {}
    with (DEST / OUTPUT).open(encoding="utf-8") as f:
        for line in f:
            e, s, n, _, revision, where, _, _, exact = map(int, line.split())
            if exact:
                out.setdefault((e, s, n), (revision, where))
    return out


def observations(need: set[int]) -> dict[int, Counter[tuple[int, int]]]:
    """Count the requested positions directly from the compact column table."""
    out = {}
    with (
        (AUGMENT / "profiles.tsv").open(encoding="ascii") as names,
        (AUGMENT / "neighbors.bin").open("rb") as rows,
    ):
        for line in names:
            code, n, _ = map(int, line.split())
            if code in need:
                out[code] = Counter(struct.iter_unpack("=II", rows.read(8 * n)))
            else:
                rows.seek(8 * n, 1)
    return out


def evidence(
    chosen: list[Change], active: dict[int, Visible]
) -> tuple[dict[int, Counter[tuple[int, int]]], dict[int, str]]:
    """Read the alphabet and columns only for these specific comparisons."""
    required = {w for x, p, partners in active.values() for w in (x, p, *partners)}
    cells = observations(required)
    for item in chosen:
        required.update((item.target, item.other))
    with (INDEX / "words").open(encoding="utf-8") as vocab:
        names = {i: w.strip() for i, w in enumerate(vocab) if i in required}
    return cells, names


def references(active: dict[int, Visible]) -> dict[int, tuple[int, int, int, str, int]]:
    """Identify the specific entry, sense, example and template line."""
    labels = source()
    data = {}
    for i, site in sites():
        if i not in active:
            continue
        example = site.example
        key = (*example.key, example.ordinal)
        revision, line = labels.get(key, (0, 0))
        url = f"https://en.wiktionary.org/wiki/{quote(example.head, safe='')}"
        if revision:
            url = f"https://en.wiktionary.org/w/index.php?oldid={revision}"
        data[i] = (*key, url + "#English", line)
    return data


def trace() -> None:
    """List actual and exchanged ending support, preserving the attribution keys."""
    chosen = list(changes())
    active = questions(chosen)
    locations = references(active)
    cells, names = evidence(chosen, active)
    print(
        "site\tentry\tsense\tordinal\turl\tline\tchange\tprevious\torigin\trole\tending\tjoint\tdirect\tpartners"
    )
    for point in chosen:
        i = point.index
        x, previous, partners = active[i]
        for role, w in (("answer", point.target), ("other", point.other)):
            nouns = (
                ",".join(sorted(names[p] for p in partners if cells[p][(previous, w)]))
                or "-"
            )
            total = sum(n for (_, c), n in cells[x].items() if c == w)
            print(
                i,
                *locations[i],
                point.increase,
                names[previous],
                names[x],
                role,
                names[w],
                cells[x][(previous, w)],
                total,
                nouns,
                sep="\t",
            )


if __name__ == "__main__":
    trace()
