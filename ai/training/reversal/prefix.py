"""Complete Y followed by the learned middle Mass, using earlier instances of both orders."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.corpus.overlap import excluded
from ai.training.reversal.boundary import BOOKS, tokens
from ai.training.reversal.discover import SCRATCH, SPLITS, read, rows
from ai.training.reversal.run import eligible_x, sources, spans, upper

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.reversal.discover import Rule
    from ai.training.reversal.run import Words

type Table = dict[Words, Counter[str]]
type Answers = dict[str, set[str]]


def winners(counts: Counter[str], within: set[str] | None = None) -> set[str]:
    """Retain all ties, optionally within a fixed set of candidates."""
    candidates = set(counts) if within is None else within
    high = max((counts[w] for w in candidates), default=0)
    return {w for w in candidates if counts[w] == high}


class Marker:
    """Rank words following the marker across all origins in training."""

    def __init__(self, counts: Counter[str], common: set[str]) -> None:
        """Keep the unrestricted leaders and order the eligible Xs once."""
        self.top = winners(counts)
        self.eligible = {w: n for w, n in counts.most_common() if eligible_x(w, common)}

    def unseen(self, direct: Counter[str]) -> set[str]:
        """Take the first frequency tier with any words unseen at this Y."""
        top: set[str] = set()
        high = 0
        for word, count in self.eligible.items():
            if count < high:
                break
            if word not in direct:
                high = count
                top.add(word)
        return top


@dataclass(slots=True)
class Observations:
    """Count each candidate only once in a paragraph for each method and origin."""

    direct: Table = field(default_factory=lambda: defaultdict(Counter))
    exchange: Table = field(default_factory=lambda: defaultdict(Counter))
    other: Table = field(default_factory=lambda: defaultdict(Counter))
    marker: Counter[str] = field(default_factory=Counter)

    def observe(self, row: list[str], rule: Rule, common: set[str]) -> None:
        """Any literal suffix witnessed even inside a longer run is direct evidence."""
        next_words: set[str] = set()
        matches: set[tuple[Words, str]] = set()
        for i, w in enumerate(row):
            if w != rule.n:
                continue
            after = row[i + 1] if i + 1 < len(row) else ""
            next_words.add(after)
            for start in range(i - 1, max(i - 4, -1), -1):
                if not upper(row[start]):
                    break
                matches.add((tuple(row[start:i]), after))
        self.marker.update(next_words)
        for y, x in matches:
            self.direct[y][x] += 1
        pairs = {
            (s, exact)
            for s, at, exact in sources(row, rule, common)
            if s.forward and (exact or any(c.isalpha() for c in row[at + 2]))
        }
        for s, exact in pairs:
            (self.exchange if exact else self.other)[s.y][s.x] += 1

    def answers(self, y: Words, marker: Marker | None = None) -> Answers:
        """Predict solely from the visible Y in a prefix ending in Y n."""
        direct = self.direct.get(y, Counter())
        seen = winners(direct)
        exchange = self.exchange.get(y, Counter())
        other = self.other.get(y, Counter())
        unseen = exchange.keys() - direct.keys()
        choices = {
            "Direct": seen,
            "Exchange": winners(exchange),
            "Other": winners(other),
            "Direct then exchange": winners(exchange, seen or None),
            "Direct then other": winners(other, seen or None),
            "Unseen exchange": winners(exchange, unseen),
        }
        if marker is not None:
            choices["Marker"] = marker.top
            choices["Direct otherwise marker"] = seen or marker.top
            choices["Exchange tie or fallback then marker"] = (
                choices["Direct then exchange"] or marker.top
            )
            choices["Other tie or fallback then marker"] = (
                choices["Direct then other"] or marker.top
            )
            choices["Marker tie or fallback"] = winners(self.marker, seen) or marker.top
            choices["Unseen exchange candidates by marker"] = winners(
                self.marker, unseen
            )
            choices["Unseen eligible marker"] = marker.unseen(direct)
        return choices


def train(rule: Rule, common: set[str]) -> Observations:
    """Use only the two earlier article groups."""
    table = Observations()
    for path in SPLITS[:2]:
        for row in rows(path):
            table.observe(row, rule, common)
    return table


def books(rule: Rule) -> Iterator[list[str]]:
    """Use the same suffix split and overlap screen as the book rewrite panel."""
    skip = excluded("test")
    with (BOOKS / "test.ids").open(encoding="utf-8") as ids:
        for doc, row in zip(ids, rows(BOOKS / "test.txt"), strict=True):
            if doc.strip() not in skip:
                yield tokens(row, rule.n)


def prompts(
    row: list[str], rule: Rule, common: set[str]
) -> Iterator[tuple[Words, int]]:
    """Select a visible endpoint and the index to predict, possibly End."""
    for i, j in spans(row):
        if j - i > 3 or (j - i == 1 and row[i].casefold() in common):
            continue
        if j < len(row) and row[j] == rule.n:
            yield tuple(row[i:j]), j + 1


@dataclass(slots=True)
class Result:
    """Keep denominators, attempted answers and exact fractional scores."""

    n: int = 0
    answered: Counter[str] = field(default_factory=Counter)
    score: dict[str, float] = field(default_factory=lambda: defaultdict(float))

    def add(self, answers: Answers, gold: str) -> None:
        """Credit a tie containing the written answer in proportion to its width."""
        self.n += 1
        for label, values in answers.items():
            self.answered[label] += bool(values)
            self.score[label] += 1 / len(values) if gold in values else 0

    def show(self, corpus: str, label: str) -> None:
        """Report coverage and fractional matches on a common denominator."""
        print(corpus, label, self.n)
        for method, total in self.answered.items():
            print(method, total, round(self.score[method], 2))


def evaluate(
    corpus: str,
    text: Iterable[list[str]],
    table: Observations,
    rule: Rule,
    common: set[str],
) -> None:
    """Stratify after prediction, retaining unknown answers and punctuation."""
    prior: set[tuple[Words, str]] = set()
    reports: dict[str, Result] = defaultdict(Result)
    marker = Marker(table.marker, common)
    print(corpus, "Marker", sorted(marker.top))
    print(corpus, "Eligible marker", sorted(marker.unseen(Counter())))
    coverage: Counter[str] = Counter()
    with (SCRATCH / f"{corpus}_new.tsv").open("w", encoding="utf-8") as found:
        for row in text:
            for y, at in prompts(row, rule, common):
                answers = table.answers(y, marker)
                direct = table.direct.get(y, Counter())
                gold = row[at] if at < len(row) else ""
                reports["All"].add(answers, gold)
                fresh = (y, gold) not in prior
                if fresh:
                    reports["Distinct"].add(answers, gold)
                    prior.add((y, gold))
                if fresh and gold not in direct:
                    reports["Distinct unseen"].add(answers, gold)
                    if answers["Unseen exchange"]:
                        reports["Answered distinct unseen"].add(answers, gold)
                        coverage["Exchange"] += gold in table.exchange[y]
                        coverage["Eligible marker"] += gold in marker.eligible
                    if gold in answers["Unseen exchange"]:
                        print(
                            " ".join(y),
                            gold,
                            len(answers["Unseen exchange"]),
                            len(answers["Exchange"]),
                            len(direct),
                            sep="\t",
                            file=found,
                        )
                if gold not in direct:
                    reports["Unseen"].add(answers, gold)
                if not direct:
                    reports["No direct"].add(answers, gold)
                if not direct and answers["Exchange"]:
                    reports["Exchange fallback"].add(answers, gold)
                if len(answers["Direct"]) > 1:
                    reports["Ties"].add(answers, gold)
                if answers["Exchange"] and answers["Other"]:
                    reports["Both"].add(answers, gold)
    for label, report in sorted(reports.items()):
        report.show(corpus, label)
    print(corpus, "Answered distinct unseen targets in candidate sets", dict(coverage))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--books", action="store_true")
    parser.add_argument("--prompt")
    args = parser.parse_args()
    learned, excluded_words = read()
    data = train(learned, excluded_words)
    if args.prompt:
        prefix = tokens(args.prompt.split(), learned.n)
        selected = next(
            (
                y
                for y, i in prompts(prefix, learned, excluded_words)
                if i == len(prefix)
            ),
            None,
        )
        if selected:
            counts = Marker(data.marker, excluded_words)
            for method, options in data.answers(selected, counts).items():
                print(
                    method, len(options), [w or "[end]" for w in sorted(options)[:10]]
                )
        else:
            print("No eligible prefix ending.")
    else:
        evaluate("Wiki", rows(SPLITS[2]), data, learned, excluded_words)
        if args.books:
            evaluate("PG", books(learned), data, learned, excluded_words)
