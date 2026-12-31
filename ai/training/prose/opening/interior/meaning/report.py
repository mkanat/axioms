"""Compare frozen text rankings on ambiguous placements of a single spelling."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.prose.opening.interior.meaning.ledger import (
    CLEAR,
    EXACT,
    FIRST,
    RULES,
    questions,
    winners,
)
from ai.training.prose.opening.interior.meaning.run import FOLDER

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.opening.interior.meaning.ledger import Question, Reference
    from ai.training.prose.opening.ledger import Tokens


def varied(choices: list[Reference]) -> bool:
    """Require two articles and two distinct observed titles independently of the author key."""
    return (
        len(choices) >= 2
        and any(v.page != choices[0].page for v in choices[1:])
        and any(v.key != choices[0].key for v in choices[1:])
    )


def sets(
    q: Question, offered: list[Reference]
) -> Iterator[tuple[str, list[Reference]]]:
    """Group only after each score has been calculated without annotations."""
    labelled = [x for x in offered if x.key]
    identical = [x for x in labelled if x.same]
    yield "start", labelled
    yield "display", identical
    if q.width == 1:
        yield "single", identical
    if not identical:
        yield "different", labelled


@dataclass
class Coverage:
    """Observe which preselected occurrences have an applicable link."""

    slots: int = 0
    offered: int = 0
    usable: int = 0
    any_hit: int = 0
    labeled: Counter[str] = field(default_factory=Counter)
    correct: Counter[str] = field(default_factory=Counter)

    def add(self, q: Question, choices: list[Reference], best: list[Reference]) -> None:
        """Count correctness at the chosen occurrence without replacing an unlabelled one."""
        self.slots += 1
        self.offered += bool(best)
        self.usable += bool(choices)
        self.any_hit += any(v.key == q.key for v in choices)
        if not choices:
            return
        kept = {v.at for v in choices}
        for rule, v in zip(RULES, best, strict=True):
            if v.at in kept:
                self.labeled[rule] += 1
                self.correct[rule] += q.key == v.key

    def original(
        self, q: Question, choices: list[Reference], candidate: Reference | None
    ) -> None:
        """Check the original selected training site, if it supplies this spelling."""
        if candidate and any(v.at == candidate.at for v in choices):
            self.labeled["tie_site"] += 1
            self.correct["tie_site"] += q.key == candidate.key


@dataclass
class Pair:
    """Count changes in selected destination under two text comparisons."""

    count: int = 0
    aligned: int = 0
    other: int = 0
    changed: int = 0
    win: int = 0
    loss: int = 0
    articles: Counter[int] = field(default_factory=Counter)
    words: Counter[int] = field(default_factory=Counter)

    def add(self, q: Question, answer: int, base: int) -> None:
        """Compare agreement with the authored label after looking up both choices."""
        a, b = answer == q.key, base == q.key
        self.count += 1
        self.aligned += a
        self.other += b
        self.changed += answer != base
        if a != b:
            self.win += a
            self.loss += b
            self.articles[q.page] += a - b
            self.words[q.word] += a - b

    def totals(self) -> Tokens:
        """Report the paired scores, article signs and spelling concentration."""
        return (
            self.count,
            self.aligned,
            self.other,
            self.changed,
            self.win,
            self.loss,
            sum(x > 0 for x in self.articles.values()),
            sum(x < 0 for x in self.articles.values()),
            max(self.articles.values(), default=0),
            min(self.articles.values(), default=0),
            sum(x > 0 for x in self.words.values()),
            sum(x < 0 for x in self.words.values()),
            max(self.words.values(), default=0),
            min(self.words.values(), default=0),
        )


@dataclass
class Group:
    """A fixed collection of article and token placements."""

    n: int = 0
    any_hit: int = 0
    articles: set[int] = field(default_factory=set)
    words: Counter[int] = field(default_factory=Counter)
    same_page: int = 0
    different_page: int = 0
    disagreement: int = 0
    both_max: int = 0
    above: int = 0
    equal: int = 0
    active: int = 0
    same_mass: int = 0
    pairs: dict[str, Pair] = field(default_factory=lambda: defaultdict(Pair))

    def add(
        self, q: Question, available: list[Reference], chosen: list[Reference]
    ) -> None:
        """Require the same annotated candidates for all competing scores."""
        self.n += 1
        self.articles.add(q.page)
        self.words[q.word] += 1
        self.any_hit += any(v.key == q.key for v in available)
        a, _, b = chosen[:3]
        self.both_max += any(
            v.aligned == a.aligned and v.reverse == b.reverse for v in available
        )
        self.above += a.aligned > b.reverse
        self.equal += a.aligned == b.reverse
        self.active += a.aligned > 0
        self.same_mass += a.mass == b.mass
        for name, v in zip(RULES, chosen, strict=True):
            self.pairs[name].add(q, a.key, v.key)
        self.pairs["mass_order"].add(q, chosen[-2].key, chosen[-1].key)
        self.pairs["far_order"].add(q, chosen[6].key, chosen[7].key)
        source = {(v.page, v.key) for v in available}
        first: dict[int, int] = {}
        for v in available:
            first.setdefault(v.page, v.key)
        self.same_page += len(source) < len(available)
        self.different_page += len(source) > len({v.key for v in available})
        self.disagreement += len(source) > len(first)
        majority, n = Counter(first.values()).most_common(1)[0]
        if n * 2 > len(first):
            self.pairs["majority"].add(q, a.key, majority)

    def show(self, name: str) -> None:
        """One line of context and the alternative comparisons in stable order."""
        print(
            "panel",
            name,
            self.n,
            len(self.articles),
            len(self.words),
            max(self.words.values(), default=0),
            self.any_hit,
            self.same_page,
            self.different_page,
            self.disagreement,
            self.both_max,
            self.above,
            self.equal,
            self.active,
            self.same_mass,
        )
        for k, p in self.pairs.items():
            print(k, *p.totals())


@dataclass
class Study:
    """Retain first placements in the original request order and track all opportunities."""

    coverage: dict[str, Coverage] = field(default_factory=lambda: defaultdict(Coverage))
    groups: dict[str, Group] = field(default_factory=lambda: defaultdict(Group))
    seen: dict[str, set[tuple[int, int]]] = field(
        default_factory=lambda: defaultdict(set)
    )
    first: dict[str, int] = field(default_factory=dict)

    def unique(self, label: str, q: Question) -> bool:
        """Keep the first qualifying cut for this physical author position."""
        address = q.row, q.position
        if address in self.seen[label]:
            return False
        self.seen[label].add(address)
        return True

    def enter(self, label: str, q: Question, eligible: list[Reference]) -> None:
        """Filter the ranking for the multiple-choice comparisons."""
        selected = winners(eligible)
        if not q.flags & EXACT:
            self.groups[label + "_unconfirmed"].add(q, eligible, selected)
            return
        self.groups[label + "_all"].add(q, eligible, selected)
        if not varied(eligible):
            return
        self.groups[label + "_ambiguous"].add(q, eligible, selected)
        leaders = [v for v in eligible if v.flags & 1]
        if varied(leaders) and self.unique(label + "_leaders", q):
            self.groups[label + "_leaders"].add(q, leaders, winners(leaders))
        if not self.unique(label, q):
            return
        groups = ["main", "first_row" if q.flags & FIRST else "later_row"]
        if self.first.get(label) != q.page:
            self.first[label] = q.page
            groups.append("first_page")
        if q.flags & CLEAR:
            groups.append("clear")
        for section in groups:
            self.groups[label + "_" + section].add(q, eligible, selected)

    def consume(self, q: Question, offers: list[Reference]) -> None:
        """Record coverage before filtering to known outcomes."""
        best = winners(offers)
        chosen = max(
            (v for v in offers if v.flags & 2), key=lambda v: v.aligned, default=None
        )
        for kind, eligible in sets(q, offers):
            key = kind + ("_verified" if q.flags & EXACT else "_unconfirmed")
            self.coverage[key].add(q, eligible, best)
            self.coverage[key].original(q, eligible, chosen)
            if eligible:
                self.enter(kind, q, eligible)

    def show(self) -> None:
        """Expose coverage and conditioned comparisons separately."""
        print("coverage set starts offered labeled possible")
        print("rule winner_labeled winner_agrees")
        for key, c in sorted(self.coverage.items()):
            print("coverage", key, c.slots, c.offered, c.usable, c.any_hit)
            for name in (*RULES, "tie_site"):
                print(name, c.labeled[name], c.correct[name])
        print(
            "panel set n pages words largest possible repeated_within repeated_across disagree_within shared_best_location aligned_higher equal_max positive same_mass"
        )
        print(
            "rule n chosen comparison changed win loss pages_up pages_down page_max page_min words_up words_down word_max word_min"
        )
        for key, row in sorted(self.groups.items()):
            row.show(key)


def calculate(file: Path) -> Study:
    """Compare all records in cut and then token order."""
    study = Study()
    for q, offers in questions(file):
        study.consume(q, offers)
    return study


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    calculate(FOLDER / f"{parser.parse_args().split}.labels").show()
