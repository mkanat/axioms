"""Propose unseen spellings from runs of consecutive signs. Compare to the exchange."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from heapq import heappop, heappush
from math import inf, log
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.grammar import pieces

from .data import END, LIMIT, MAIN, PANELS, SOURCE, START, Text, divide, lines
from .english import samples
from .joins import Grid, propose
from .score import HEADERS, RESULTS, Task, save

if TYPE_CHECKING:
    from .data import Line, Records, Rows
    from .score import Values

type Setting = tuple[int, bool]
SETTINGS: tuple[Setting, ...] = tuple(
    (k, tokens) for k in range(1, 5) for tokens in (False, True)
)
BUDGET = 1000


class Chain:
    """The fraction of times each sign followed the previous k signs."""

    def __init__(self, words: Counter[str], k: int, *, tokens: bool) -> None:
        """Count every occurrence of a word or each distinct spelling once."""
        self.k = k
        self.words = words
        counts: dict[Line, Counter[str]] = defaultdict(Counter)
        for word, n in words.items():
            row = (START,) * k + pieces(word) + (END,)
            for i in range(k, len(row)):
                counts[row[i - k : i]][row[i]] += n if tokens else 1
        self.cost = {
            past: {s: log(follow.total()) - log(n) for s, n in follow.items()}
            for past, follow in counts.items()
        }

    def price(self, word: str) -> float:
        """Negative log probability, infinite if any run was never seen."""
        row = (START,) * self.k + pieces(word) + (END,)
        return sum(
            self.cost.get(row[i - self.k : i], {}).get(row[i], inf)
            for i in range(self.k, len(row))
        )

    def ranked(self, limit: int) -> list[str]:
        """Expand the cheapest prefix first, so words finish in order of probability."""
        heap: list[tuple[float, str, Line, bool]] = [
            (0.0, "", (START,) * self.k, False)
        ]
        result: list[str] = []
        while heap and len(result) < limit:
            cost, text, past, done = heappop(heap)
            if done:
                if text and text not in self.words:
                    result.append(text)
                continue
            for sign, more in self.cost[past].items():
                if sign == END:
                    heappush(heap, (cost + more, text, past, True))
                else:
                    heappush(heap, (cost + more, text + sign, (*past[1:], sign), False))
        return result


def count(rows: Rows) -> Counter[str]:
    """Words with their occurrences."""
    return Counter(w for row in rows for w in row)


def choose(groups: list[Rows]) -> tuple[Setting, dict[Setting, int]]:
    """Withhold each training group in turn. Never consult the test text."""
    hits: Counter[Setting] = Counter()
    for i, held in enumerate(groups):
        words = count([r for j, g in enumerate(groups) if j != i for r in g])
        targets = count(held).keys() - words.keys()
        for k, tokens in SETTINGS:
            offers = Chain(words, k, tokens=tokens).ranked(BUDGET)
            hits[(k, tokens)] += len(targets & set(offers))
    return max(SETTINGS, key=lambda s: hits[s]), dict(hits)


def load(sample: int | None, panel: str) -> tuple[list[Rows], Records]:
    """Training text by folio group, and the withheld records."""
    train, test = divide(SOURCE, panel)
    folds = sorted({r.fold for r in train})
    if sample is None:
        return [lines([r for r in train if r.fold == f]) for f in folds], test
    groups: list[Rows] = [
        [row for x in samples.samples()[sample] if x.fold == f for row in x.matched]
        for f in folds
    ]
    _, held = samples.divide(sample, panel)
    records = [
        type(r)(r.name, r.folio, r.quire, clear=True, line=t)
        for r, t in zip(test, held, strict=True)
    ]
    return groups, records


def evaluate(job: tuple[int | None, str]) -> dict[str, list[Values]]:
    """Make every list from training text, then score them together."""
    groups, test = load(*job)
    text = Text([r for g in groups for r in g])
    chosen, inner = choose(groups)
    chains = {(k, t): Chain(text.words, k, tokens=t) for k, t in SETTINGS}
    offers = {
        f"chain{k}-{'tokens' if t else 'types'}": chain.ranked(LIMIT)
        for (k, t), chain in chains.items()
    }
    offers["chosen"] = chains[chosen].ranked(LIMIT)
    offers["exchange"] = [
        w for _, w in propose(text, Grid(text.forms), spelling=True)["strict"]
    ]
    offers["exchange-by-chain"] = sorted(
        offers["exchange"], key=lambda w: (chains[chosen].price(w), w)
    )
    task = Task(text, test, "word", {w for table in offers.values() for w in table})
    name = ("voynich" if job[0] is None else f"brown{job[0]}", job[1])
    result: dict[str, list[Values]] = {
        "chains": [
            (*name, *row)
            for rule, table in offers.items()
            for row in task.result(rule, table)
        ],
        "chains-overlap": [],
        "chains-chosen": [
            (
                *name,
                k,
                "tokens" if t else "types",
                inner[(k, t)],
                int((k, t) == chosen),
            )
            for k, t in SETTINGS
        ],
    }
    for budget in (100, BUDGET, LIMIT):
        a, b = (
            task.targets.keys() & set(offers[r][:budget])
            for r in ("chosen", "exchange")
        )
        shared = set(offers["chosen"][:budget]) & set(offers["exchange"][:budget])
        result["chains-overlap"].append(
            (*name, budget, len(shared), len(a & b), len(a - b), len(b - a))
        )
    return result


LABELS = {
    "chains": "sample " + HEADERS["open"],
    "chains-overlap": "sample panel budget shared_offers both chain_only exchange_only",
    "chains-chosen": "sample panel k weight inner_hits chosen",
}


def main() -> None:
    """Run Voynich on all panels and English on the five folio groups."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--out", type=Path, default=RESULTS)
    args = parser.parse_args()
    jobs: list[tuple[int | None, str]] = [(None, p) for p in PANELS]
    jobs += [(s, p) for s in samples.SAMPLES for p in MAIN]
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        blocks = list(pool.map(evaluate, jobs))
    for name, header in LABELS.items():
        save(args.out / f"{name}.tsv", header, (r for b in blocks for r in b[name]))


if __name__ == "__main__":
    main()
