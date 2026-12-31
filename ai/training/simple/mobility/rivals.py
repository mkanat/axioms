"""Require a choice between two new spellings after X has been dropped."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import groupby
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.answers import articles, contains, correct
from ai.training.simple.mobility.positions import FILES, addresses, entries
from ai.training.simple.mobility.rankings import Results
from ai.training.simple.mobility.train import OUT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.simple.mobility.answers import Article
    from ai.training.simple.mobility.positions import Entry

ORIGINS = ("all", "joint", "left", "right", "back", "near")
READING = Struct(f"<{3 + 3 * len(ORIGINS)}I")
METHODS = tuple(f"{name}-{base}" for base in ("dropped", "total") for name in ORIGINS)


class Rival(NamedTuple):
    """A contextual ballot for one of several alternatives in the same article."""

    k: int
    row: int
    i: int
    counts: tuple[int, ...]


class Trial(NamedTuple):
    """Exactly one available alternative is present after X disappeared."""

    chosen: Rival
    offers: dict[int, Rival]


def ballots(path: Path) -> Iterator[Rival]:
    """Read the compact votes for the same underlying X observations."""
    with path.open("rb") as f:
        while block := f.read(READING.size * 4096):
            for v in READING.iter_unpack(block):
                yield Rival(v[0], v[1], v[2], v[3:])


def valid(
    questions: Iterable[Rival],
    dictionary: list[Entry],
    rows: list[Article],
    counts: Counter[str],
) -> list[Trial]:
    """Classify cases without looking at the candidate rankings."""
    result = []
    offered: defaultdict[int, dict[int, Rival]] = defaultdict(dict)
    for v in questions:
        offered[v.row][v.k] = v
        counts["questions"] += 1
    for page, pool in offered.items():
        if len(pool) < 2:
            raise ValueError("A question without an alternative")
        counts["active"] += 1
        target = rows[page].simple
        if not target:
            counts["blank"] += 1
            continue
        if contains(target, dictionary[next(iter(pool))].x):
            counts["kept"] += 1
            continue
        present = [k for k in pool if contains(target, dictionary[k].y)]
        if len(present) == 1:
            counts["one"] += 1
            result.append(Trial(pool[present[0]], pool))
        else:
            counts["none" if not present else "many"] += 1
    return sorted(result, key=lambda t: rows[t.chosen.row].order)


def assignments(
    options: list[Trial], dictionary: list[Entry]
) -> Iterator[tuple[Trial, Trial]]:
    """Hold both candidate alternatives available on both pages."""
    used: set[int] = set()
    for i, a in enumerate(options):
        if i in used:
            continue
        x = a.chosen.k
        for j in range(i + 1, len(options)):
            if j in used:
                continue
            b = options[j]
            y = b.chosen.k
            if x == y or x not in b.offers or y not in a.offers:
                continue
            if not set(dictionary[x].y).isdisjoint(dictionary[y].y):
                continue
            used.update((i, j))
            yield a, b
            break


def margin(a: Rival, b: Rival, method: int, base: int) -> tuple[int, int]:
    """Use the same number of observed training articles for both alternatives."""
    j = method * 3
    if (
        a.row != b.row
        or a.i != b.i
        or a.counts[j + 1 : j + 3] != b.counts[j + 1 : j + 3]
    ):
        raise ValueError("Candidates would receive different source evidence")
    return (a.counts[j] - b.counts[j], a.counts[j + base])


def sign(a: Trial, b: Trial, method: int, base: int) -> int:
    """Return one, zero, minus one, or two for absence of qualifying evidence."""
    first, n = margin(a.chosen, a.offers[b.chosen.k], method, base)
    second, m = margin(b.chosen, b.offers[a.chosen.k], method, base)
    if not n or not m:
        return 2
    change = first * m + second * n
    if method == 0 and change:
        raise ValueError("The same two unconditional offers distinguished these uses")
    return (change > 0) - (change < 0)


def categories(
    pair: tuple[Trial, Trial], dictionary: list[Entry], rows: list[Article]
) -> Iterator[str]:
    """Report the late discoveries and actual changes between both outer neighbors."""
    offered = [t.chosen for t in pair]
    later = max(dictionary[c.k].round for c in offered)
    yield "all"
    yield f"through-{later}"
    if later > 1:
        yield "later"
    if all(rows[c.row].clean for c in offered):
        yield "clean"
    if all(
        correct(rows[c.row], c.i, dictionary[c.k], dictionary[c.k].y) for c in offered
    ):
        yield "aligned"


def aggregate(ledger: Path, rows: list[Article], dictionary: list[Entry]) -> None:
    """Save all assignment decisions before pooling them, including every tie."""
    scores = ledger.with_suffix(".scores")
    scores.mkdir(exist_ok=True)
    counts: Counter[str] = Counter()
    totals: defaultdict[tuple[str, str], Results] = defaultdict(Results)
    stream = ballots(ledger.with_suffix(".rivals.bin"))
    with (scores / "choices.tsv").open("w", encoding="utf-8") as out:
        print(
            "first", "first_page", "second", "second_page", *METHODS, sep="\t", file=out
        )
        for group, (_, questions) in enumerate(
            groupby(stream, key=lambda c: dictionary[c.k].x)
        ):
            active = valid(questions, dictionary, rows, counts)
            for a, b in assignments(active, dictionary):
                counts["pairs"] += 1
                values = [sign(a, b, i, d) for d in (1, 2) for i in range(len(ORIGINS))]
                print(
                    a.chosen.k,
                    a.chosen.row,
                    b.chosen.k,
                    b.chosen.row,
                    *values,
                    sep="\t",
                    file=out,
                )
                joint = values[ORIGINS.index("joint")]
                for section in categories((a, b), dictionary, rows):
                    for name, v in zip(METHODS, values, strict=True):
                        totals[(section, name)].include(
                            group, v, 0 if joint == 2 else joint
                        )
    save(scores, totals, counts)
    print(ledger, counts, flush=True)


def save(
    folder: Path, totals: dict[tuple[str, str], Results], counts: Counter[str]
) -> None:
    """Write denominators, conditional scores, and per-X means."""
    with (folder / "rivals.tsv").open("w", encoding="utf-8") as out:
        print(
            "scope",
            "method",
            "pairs",
            "wins",
            "ties",
            "missing",
            "losses",
            "share",
            "types",
            "macro",
            "better",
            "worse",
            sep="\t",
            file=out,
        )
        for (label, name), group in sorted(totals.items()):
            print(label, name, *group.summarize(), sep="\t", file=out)
    with (folder / "rival_counts.tsv").open("w", encoding="utf-8") as out:
        for role, count in sorted(counts.items()):
            print(role, count, sep="\t", file=out)


def assess(split: str, *, different: bool) -> None:
    """Restrict the reader to already published ordinary questions."""
    _, ledger = addresses(split, different=different)
    if not ledger.with_suffix(".rivals.sha256").exists():
        raise ValueError("Publish rival ballots first")
    aggregate(
        ledger, articles(split, different=different), entries(OUT / "exchanges.tsv")
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=FILES)
    parser.add_argument("--different", action="store_true")
    args = parser.parse_args()
    assess(args.split, different=args.different)
