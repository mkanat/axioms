"""Measure exact runs and the first unsupported position after frozen commitments."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.prose.opening.interior.live.rollout.batch import HERE, Writer
from ai.training.prose.opening.interior.live.rollout.follow import (
    LIMIT,
    POLICIES,
    Route,
)
from ai.training.prose.opening.interior.live.rollout.step import COMPARE, RULES
from ai.training.prose.opening.interior.resolve.report import Evidence
from ai.training.prose.opening.interior.resolve.run import DEST, starts

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.interior.live.rollout.follow import Result
    from ai.training.prose.opening.interior.resolve.report import Reference
    from ai.training.prose.opening.interior.resolve.run import Start
    from ai.training.prose.opening.ledger import Tokens

MAIN = "pair_shared"
SECOND = "prefix_shared"
SMALL = (
    MAIN,
    "pair_1",
    "pair_6",
    "pair_past",
    "pair_near",
    "pair_block",
    SECOND,
    "prefix_1",
    "prefix_6",
    "prefix_past",
    "one_col_1",
    "one_1",
    "common_6",
)


@dataclass
class Comparison:
    """Count paired differences, retaining net changes within each article."""

    win: int = 0
    loss: int = 0
    pages: Counter[int] = field(default_factory=Counter)

    def add(self, page: int, *, outcome: bool, base: bool) -> None:
        """Record a gain or loss only when one choice is correct."""
        if outcome != base:
            self.win += outcome
            self.loss += base
            self.pages[page] += outcome - base

    def counts(self) -> Tokens:
        """Return cuts and article signs."""
        return (
            self.win,
            self.loss,
            sum(x > 0 for x in self.pages.values()),
            sum(x < 0 for x in self.pages.values()),
        )


@dataclass
class Counts:
    """Hits at fixed lengths and through earlier End on these exact runs."""

    first: int = 0
    second: int = 0
    third: int = 0
    six: int = 0
    twelve: int = 0
    limit: int = 0
    earlier: int = 0
    full: int = 0
    short: int = 0
    again: int = 0
    more: int = 0
    pairs: Comparison = field(default_factory=Comparison)
    other: Comparison = field(default_factory=Comparison)

    def add(self, r: Reference, out: Result, base: Result, alternative: Result) -> None:
        """Compare every writer with the two variable width rules."""
        m = min(out.hits, r.n)
        self.first += out.hits > 0
        self.second += m >= 2
        self.third += m >= 3
        self.six += m >= 6
        self.twelve += m >= 12
        self.limit += m >= LIMIT
        self.earlier += out.hits >= min(6, r.n + 1)
        self.full += out.hits >= min(LIMIT, r.n + 1)
        self.short += out.hits > r.n
        self.again += out.calls > 1
        self.more += out.doubles > 0
        if r.n >= 6:
            self.pairs.add(r.page, outcome=base.hits >= 6, base=m >= 6)
            self.other.add(r.page, outcome=alternative.hits >= 6, base=m >= 6)

    def single(self) -> Tokens:
        """Compare the original six-position measurements before taking another step."""
        return self.first, self.second, self.third, self.six, self.earlier

    def totals(self) -> Tokens:
        """Report all measures including paired outcomes."""
        return (
            *self.single(),
            self.twelve,
            self.limit,
            self.full,
            self.short,
            self.again,
            self.more,
            *self.pairs.counts(),
            *self.other.counts(),
        )


@dataclass
class Group:
    """Apply all available policies to the same requests."""

    n: int = 0
    n2: int = 0
    n3: int = 0
    n6: int = 0
    n12: int = 0
    n24: int = 0
    pages: set[int] = field(default_factory=set)
    results: dict[str, Counts] = field(default_factory=lambda: defaultdict(Counts))

    def add(self, r: Reference, values: dict[str, Result], *, full: bool) -> None:
        """Measure even when the first call produced an immediate End."""
        self.n += 1
        self.n2 += r.n >= 2
        self.n3 += r.n >= 3
        self.n6 += r.n >= 6
        self.n12 += r.n >= 12
        self.n24 += r.n >= LIMIT
        if r.n >= 6:
            self.pages.add(r.page)
        for name in tuple(POLICIES) if full else SMALL:
            self.results[name].add(r, values[name], values[MAIN], values[SECOND])

    def show(self, key: str) -> None:
        """First report the population, then every measured horizon."""
        print(
            "panel",
            key,
            self.n,
            self.n2,
            self.n3,
            self.n6,
            self.n12,
            self.n24,
            self.n - self.n24,
            len(self.pages),
        )
        for name, result in self.results.items():
            print(name, *result.totals())


@dataclass
class Local:
    """Agreements with the old alignment and the outside literal supporter."""

    n: int = 0
    real: int = 0
    same_g: int = 0
    same_d: int = 0
    other: int = 0
    new_ok: int = 0
    paired: Comparison = field(default_factory=Comparison)

    def add(self, page: int, words: Tokens) -> None:
        """Count choices in a single column where both sides had reached the preceding one."""
        expected, g, d, answer = words
        self.n += answer == expected
        self.real += bool(expected) and answer == expected
        self.same_g += answer == g
        self.same_d += answer == d
        self.other += answer not in {g, d}
        self.new_ok += (answer not in {g, d}) and answer == expected
        self.paired.add(page, outcome=answer == expected, base=g == expected)

    def counts(self) -> Tokens:
        """Include the number recovered by choosing neither initial spelling."""
        return (
            self.n,
            self.real,
            self.same_g,
            self.same_d,
            self.other,
            self.new_ok,
            *self.paired.counts(),
        )


@dataclass
class Point:
    """The same initial branch followed to one side of its support boundary."""

    trials: int = 0
    real: int = 0
    doubles: int = 0
    sole: int = 0
    articles: set[int] = field(default_factory=set)
    totals: dict[str, Local] = field(default_factory=lambda: defaultdict(Local))

    def add(self, r: Reference, route: Route, rule: str, j: int) -> None:
        """Read one fresh decision at the reached cut. j positions were already taken."""
        x = route.at(0).options[rule]
        if not 0 < j <= x.k or x.words[:j] != route.expected[:j]:
            raise ValueError("Unreached position requested")
        g = x.words[j]
        d = x.outside[j] if j == x.k else g
        y = route.expected[j]
        if j == x.k and g == d:
            raise ValueError("Expected opposing spellings")
        new = route.check_width(j)
        self.trials += 1
        self.real += y != 0
        self.doubles += new.double
        self.sole += new.sites == 1
        self.articles.add(r.page)
        for name, word in (("old_g", g), ("old_d", d)):
            self.totals[name].add(r.page, (y, g, d, word))
        for name in RULES:
            self.totals[name].add(r.page, (y, g, d, new.options[name].words[0]))

    def show(self, label: str) -> None:
        """Report the conditional population and every same-cut response."""
        print(
            "local",
            label,
            self.trials,
            self.real,
            self.doubles,
            self.sole,
            len(self.articles),
        )
        for name, result in self.totals.items():
            print(name, *result.counts())


def panels(route: Route, r: Reference, *, first: bool) -> Iterator[str]:
    """Report both support lengths and article and overlap screens."""
    yield "all"
    yield "first_row" if r.first else "later_row"
    if first:
        yield "first_page"
    if r.clear:
        yield "clear"
    if r.unseen:
        yield "new"
    for rule in COMPARE:
        k = route.at(0).options[rule].k
        yield rule + str(k)
        if 0 < k < 6:
            yield rule + "_partial"


def diagnostic(
    table: dict[str, Point], route: Route, r: Reference, *, first: bool
) -> None:
    """Compare reopening before or just after the last supported position."""
    for rule in COMPARE:
        x = route.at(0).options[rule]
        if not x.k:
            continue
        end = min(len(x.words), x.k)
        hit = route.reach(rule)
        if end > 1 and hit >= end - 1:
            where = "inside" if x.k < 6 else "complete"
            table[rule + "_" + where].add(r, route, rule, end - 1)
            table[rule + "_" + where + str(x.k)].add(r, route, rule, end - 1)
        if x.k < 6 and hit == x.k:
            suffix = ["", str(x.k)]
            if r.clear:
                suffix.append("_clear")
            if first:
                suffix.append("_first")
            if r.unseen:
                suffix.append("_new")
            for tag in suffix:
                table[rule + "_cross" + tag].add(r, route, rule, x.k)


def cases(split: str) -> Iterator[tuple[Start, Reference, Route]]:
    """Join the six-position reference and the longer paragraph continuation."""
    evidence = Evidence("full", split)
    writer = Writer(split)
    for s in starts(DEST / f"{split}.table"):
        if not s.tied:
            continue
        r = evidence.reference(s)
        q = s.entry
        at = evidence.target.starts[q.row] + q.cut
        expected = tuple(evidence.target.text[at : at + min(LIMIT, r.n + 1)])
        route = Route(writer.read, q.number, expected)
        answer = route.at(0)
        if not answer.double or answer.width != s.width or answer.sites != s.sites:
            raise ValueError("Missing original alignment")
        yield s, r, route


def verify(split: str, full: Group) -> None:
    """Require identical counts for all original decisions before reopening."""
    root = HERE.parents[1] / "mutual"
    columns = (root / "columns" / f"{split}-report.txt").read_text(encoding="ascii")
    table = columns.split("group all ", 1)[1].split("group ", 1)[0]
    header, *values = table.splitlines()
    if tuple(map(int, header.split())) != (
        full.n,
        full.n2,
        full.n3,
        full.n6,
        len(full.pages),
    ):
        raise ValueError("Earlier count changed")
    old = (root / f"{split}-report.txt").read_text(encoding="ascii")
    values.extend(old.split("panel all ", 1)[1].split("panel ", 1)[0].splitlines()[1:])
    counts = {line.split()[0]: tuple(map(int, line.split()[1:6])) for line in values}
    labels = {"pair": "joint", "both_tie": "tie", "opening_col": "switched"}
    for name in RULES:
        previous = counts[labels.get(name, name)]
        if full.results[name + "_6"].single() != previous:
            raise ValueError((name, "Single-offer counts differ"))


def report(split: str) -> None:
    """Stop individual trajectories at the first divergence from the reference."""
    rows: dict[str, Group] = defaultdict(Group)
    local: dict[str, Point] = defaultdict(Point)
    last = -1
    for _, r, route in cases(split):
        first = r.page != last
        last = r.page
        results = route.all()
        for key in panels(route, r, first=first):
            rows[key].add(
                r,
                results,
                full=key in {"all", "first_page", "pair_partial", "prefix_partial"},
            )
        diagnostic(local, route, r, first=first)
    verify(split, rows["all"])
    print("panel key n n2 n3 n6 n12 n24 nEnd pages6")
    print(
        "rule one two three six through6 twelve limit through24 exactEnd another_call another_double pair_w6 pair_l6 pair_up6 pair_down6 prefix_w6 prefix_l6 prefix_up6 prefix_down6"
    )
    for key, row in rows.items():
        row.show(key)
    print("local key reached real new_double sole_site pages")
    print(
        "rule hits real_hits same_G same_D other correct_other wins losses pages_up pages_down"
    )
    for key in sorted(local):
        local[key].show(key)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    report(parser.parse_args().split)
