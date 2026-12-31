"""Compare our word divider to ordinary probability models on unspaced lines."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import cached_property
from itertools import chain
from math import exp, inf, log
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.grammar import pieces

from .benefit import Prefixes, spans
from .chains import Chain, choose, load
from .data import END, LIMIT, MAIN, PANELS, START, Text
from .divisions import Inventory
from .english import samples
from .existing_order import Projection
from .joins import Grid, propose
from .score import RESULTS, save

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from .data import Line, Rows
    from .score import Values

type Divider = Callable[[Line], Line]
SPACE = " "
WIDTHS = range(1, 8)
BASE = "exchange10000"


class Words:
    """The most probable sequence of words, ignoring which ones are neighbors."""

    def __init__(self, text: Text, letters: Chain) -> None:
        """Reserve the share of training words seen once for the letter chain."""
        self.words = text.words
        self.total = text.words.total()
        self.new = sum(n == 1 for n in text.words.values()) / self.total
        self.letters = letters
        self.longest = max(map(len, text.letters.values()))
        self.known: dict[str, float] = {}

    def cost(self, word: str) -> float:
        """Negative log probability of one word."""
        if word not in self.known:
            spelled = self.letters.price(word)
            p = (1 - self.new) * self.words[word] / self.total
            if spelled < inf:
                p += self.new * exp(-spelled)
            self.known[word] = -log(p) if p else inf
        return self.known[word]

    def divide(self, signs: Line) -> Line:
        """Best path to each position in turn. Empty if nothing is possible."""
        best: list[tuple[float, Line]] = [(0.0, ())]
        for j in range(1, len(signs) + 1):
            options = [
                (best[i][0] + self.cost(word), (*best[i][1], word))
                for i in range(max(0, j - self.longest), j)
                if best[i][0] < inf
                for word in ("".join(signs[i:j]),)
            ]
            best.append(min(options, default=(inf, ())))
        return best[-1][1] if best[-1][0] < inf else ()


class Spaced:
    """One chain over signs and spaces, smoothed by the number of followers."""

    def __init__(self, rows: Rows, k: int) -> None:
        """Count followers of every run up to k long."""
        self.k = k
        self.next: dict[Line, Counter[str]] = defaultdict(Counter)
        for row in rows:
            body = chain.from_iterable((SPACE, *pieces(w)) for w in row)
            line = (START,) * k + tuple(body)[1:] + (END,)
            for i in range(k, len(line)):
                for n in range(k + 1):
                    self.next[line[i - n : i]][line[i]] += 1
        self.known: dict[tuple[Line, str], float] = {}

    @cached_property
    def floor(self) -> float:
        """An equal share for every sign seen in training and one never seen."""
        return 1 / (len(self.next[()]) + 1)

    def chance(self, past: Line, sign: str) -> float:
        """Witten-Bell. Runs with many different followers trust shorter runs more."""
        if (past, sign) not in self.known:
            shorter = self.chance(past[1:], sign) if past else self.floor
            follow = self.next.get(past)
            self.known[(past, sign)] = (
                (follow[sign] + len(follow) * shorter) / (follow.total() + len(follow))
                if follow
                else shorter
            )
        return self.known[(past, sign)]

    def divide(self, signs: Line) -> Line:
        """Decide about every gap together. The state is the last k signs and spaces."""
        states: dict[Line, tuple[float, str]] = {(START,) * self.k: (0.0, "")}
        for i, sign in enumerate(signs):
            after: dict[Line, tuple[float, str]] = {}
            for past, (cost, text) in states.items():
                routes = [(past, cost, text)]
                if i:
                    gap = cost - log(self.chance(past, SPACE))
                    routes.append(((*past, SPACE)[1:], gap, text + SPACE))
                for before, spent, written in routes:
                    option = (spent - log(self.chance(before, sign)), written + sign)
                    now = (*before, sign)[1:]
                    if now not in after or option < after[now]:
                        after[now] = option
            states = after
        _, text = min(
            (cost - log(self.chance(past, END)), text)
            for past, (cost, text) in states.items()
        )
        return tuple(text.split(SPACE))


def widths(groups: list[Rows]) -> dict[int, int]:
    """Complete lines recovered inside training, withholding each group in turn."""
    exact: Counter[int] = Counter()
    for i, held in enumerate(groups):
        rows = [r for j, g in enumerate(groups) if j != i for r in g]
        for k in WIDTHS:
            model = Spaced(rows, k)
            exact[k] += sum(model.divide(pieces("".join(r))) == r for r in held)
    return dict(exact)


def ours(text: Text, new: dict[str, list[str]]) -> Iterator[tuple[str, Divider]]:
    """Compare weakest boundaries with each list of new spellings."""
    engine = Prefixes(Projection(text.rows))

    def solver(lexicon: Inventory) -> Divider:
        def divide(signs: Line) -> Line:
            result = engine.construct(signs, lexicon)
            return result.example if result and result.ties == 1 else ()

        return divide

    yield "known", solver(Inventory(set(text.words)))
    for name, forms in new.items():
        for limit in (1000, LIMIT):
            yield f"{name}{limit}", solver(Inventory({*text.words, *forms[:limit]}))


def dividers(
    groups: list[Rows], inner: dict[int, int]
) -> Iterator[tuple[str, Divider]]:
    """Fit every method on training text alone."""
    text = Text([r for g in groups for r in g])
    k, tokens = choose(groups)[0]
    letters = Chain(text.words, k, tokens=tokens)
    strict = [w for _, w in propose(text, Grid(text.forms), spelling=True)["strict"]]
    yield from ours(
        text,
        {
            "exchange": strict,
            "chain": letters.ranked(LIMIT),
            "exchange-by-chain": sorted(strict, key=lambda w: (letters.price(w), w)),
        },
    )
    yield "words", Words(text, letters).divide
    yield "spaced", Spaced(text.rows, max(WIDTHS, key=lambda w: inner[w])).divide


FIELDS = "lines answered exact gain loss correct proposed original"


def evaluate(job: tuple[int | None, str]) -> dict[str, list[Values]]:
    """Every method sees the same lines. Compare each to the 10,000 exchange words."""
    groups, held = load(*job)
    known = {w for g in groups for r in g for w in r}
    inner = widths(groups)
    methods = dict(dividers(groups, inner))
    totals: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for rec in held:
        signs = pieces("".join(rec.line))
        kinds = ["all"]
        kinds += ["clear"] * rec.clear
        kinds += ["new-word"] * (not known.issuperset(rec.line))
        kinds += ["eight-plus"] * (len(rec.line) >= 8)
        answers = {name: divide(signs) for name, divide in methods.items()}
        for name, answer in answers.items():
            exact = answer == rec.line
            base = answers[BASE] == rec.line
            for kind in kinds:
                totals[(name, kind)].update(
                    lines=1,
                    answered=int(bool(answer)),
                    exact=int(exact),
                    gain=int(exact and not base),
                    loss=int(base and not exact),
                    correct=len(spans(rec.line) & spans(answer)),
                    proposed=len(answer),
                    original=len(rec.line),
                )
    source = ("voynich" if job[0] is None else f"brown{job[0]}", job[1])
    return {
        "dividers": [
            (*source, *key, *(c[f] for f in FIELDS.split()))
            for key, c in totals.items()
        ],
        "dividers-widths": [(*source, k, inner[k]) for k in WIDTHS],
    }


LABELS = {
    "dividers": "sample panel method group " + FIELDS,
    "dividers-widths": "sample panel k inner_lines",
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
