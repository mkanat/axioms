"""Compare every sealed size on identical openings, with article-level paired counts."""

from __future__ import annotations

import argparse
import csv
import time
from collections import Counter, defaultdict
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.run import home
from ai.training.prose.scale.shared import TAGS
from ai.training.prose.scale.write.choices import LITERAL
from ai.training.prose.scale.write.counts import Match, Pair, Totals
from ai.training.prose.scale.write.ledger import check, parents, root
from ai.training.prose.scale.write.observations import PANEL, RULES, rows

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.scale.write.ledger import Position
    from ai.training.prose.scale.write.observations import Ballot, Query


LINKS = tuple((a, b) for b in TAGS for a in parents(b))
LADDERS = (TAGS[::2], (*TAGS[1::2], "full"))
GROWTH = (*LINKS, (TAGS[0], "full"), (TAGS[1], "full"))
DIRECT_PAIRS = tuple(
    (a + s, b + s)
    for s in ("", "_col")
    for a, b in (
        ("short_one", "text"),
        ("one", "text"),
        ("confirmed", "text"),
        ("alone", "text"),
        ("history", "text"),
        ("no_history", "text"),
        ("no_confirmed", "text"),
        ("one", "short_one"),
        ("one", "confirmed"),
        ("one", "history"),
    )
)
LONG_PAIRS = (
    ("literal6", "text6"),
    ("confirmed6", "text6"),
    ("alone6", "text6"),
    ("history6", "text6"),
    ("literal1", "text1"),
    ("text1", "text6"),
    ("whole1", "text6"),
    ("column6", "text6"),
    ("text1", "whole1"),
    ("text1", "column6"),
)

type Numeric = Mapping[str, int | str]
type Key = tuple[str, ...]
SLICES = frozenset(
    (
        *RULES,
        *LITERAL,
        "short_one",
        "short_one_col",
        "text6",
        "text1",
        "literal6",
        "literal1",
    )
)


class Link(NamedTuple):
    """Two nested corpora and the choices at a common position."""

    before: str
    after: str
    old: Ballot
    new: Ballot


@dataclass(slots=True)
class Widths:
    """Separate available sites from correct choices."""

    n: int = 0
    missing: int = 0
    absent_last: int = 0
    aligned: int = 0
    width_total: int = 0
    width_ge_3: int = 0
    width_ge_6: int = 0
    width_ge_12: int = 0
    width_ge_32: int = 0
    entire: int = 0
    one_site: int = 0
    one_article: int = 0
    three_articles: int = 0
    tie_whole: int = 0
    tie_next: int = 0

    def note(self, cut: int, v: Position) -> None:
        """Record counts at the longest matching ending."""
        self.n += 1
        self.missing += v.missing_prefix > 0
        self.absent_last += v.missing_last
        self.aligned += v.width > 0
        self.width_total += v.width
        self.width_ge_3 += v.width >= 3
        self.width_ge_6 += v.width >= 6
        self.width_ge_12 += v.width >= 12
        self.width_ge_32 += v.width >= 32
        self.entire += v.width == cut
        self.one_site += v.sites == 1
        self.one_article += v.pages == 1
        self.three_articles += v.pages >= 3
        self.tie_whole += bool(v.flags & 1)
        self.tie_next += bool(v.flags & 4)


def growth(a: Position, b: Position) -> str:
    """Classify the positional observation before using any reference answer."""
    if a.n != b.n or b.width < a.width or a.missing_prefix < b.missing_prefix:
        raise ValueError((a, b))
    if not a.width:
        return "new_last" if b.width else "absent"
    if a.width < b.width:
        return "wider"
    if b.sites < a.sites or b.pages < a.pages:
        raise ValueError("Lost sites at unchanged width")
    if b.sites == a.sites and b[:7] != a[:7]:
        raise ValueError("Identical support has incompatible reported counts")
    return "same_more" if b.sites > a.sites else "same_sites"


def selected(method: str, questions: tuple[str, ...]) -> tuple[str, ...]:
    """Choose the designated question for a column or whole comparison."""
    if method.endswith("_col"):
        return ("next",)
    return ("through6", "six") if "six" in questions else ("through6",)


class Survey:
    """Use a separate set of counters for each panel."""

    def __init__(self) -> None:
        """Construct every cell from original, per-article outcomes."""
        self.totals: dict[Key, Totals] = defaultdict(Totals)
        self.position: dict[Key, Widths] = defaultdict(Widths)
        self.ordered: dict[Key, Pair] = defaultdict(Pair)
        self.control: dict[Key, Pair] = defaultdict(Pair)
        self.decompose: dict[Key, Pair] = defaultdict(Pair)
        self.by_width: dict[Key, Pair] = defaultdict(Pair)
        self.origins: dict[Key, Pair] = defaultdict(Pair)
        self.series: Counter[Key] = Counter()
        self.combinations: Counter[Key] = Counter()

    def accuracy(self, q: Query, data: dict[str, Ballot]) -> None:
        """Use the same eligibility for each method and training size."""
        if q.long:
            ref = Match(q.goal, q.goal)
            self.totals[("author", "author", "all")].note(q.goal, ref, long=True)
        for tag, b in data.items():
            self.position[(tag,)].note(q.o.cut, b.pos)
            for k, v in b.results.items():
                scopes = q.scopes if k in SLICES else ("all",)
                for scope in scopes:
                    self.totals[(tag, k, scope)].note(q.goal, v, long=q.long)

    def methods(self, q: Query, data: dict[str, Ballot]) -> None:
        """Compare the controls on all common opportunities."""
        metrics = q.metrics
        for tag, b in data.items():
            for before, after in LONG_PAIRS if q.long else DIRECT_PAIRS:
                questions = metrics if q.long else selected(after, metrics)
                for question in questions:
                    cell = (tag, before, after, question)
                    self.control[cell].note(
                        q.o.page, b.results[before], b.results[after], question
                    )

    def progression(self, q: Query, data: dict[str, Ballot]) -> None:
        """Preserve the order of successes within each complementary ladder."""
        for chain in LADDERS:
            for rule in (
                ("text6", "text1", "literal6", "literal1")
                if q.long
                else (*RULES, *LITERAL)
            ):
                methods = q.metrics if q.long else selected(rule, q.metrics)
                for question in methods:
                    status = "".join(
                        "1" if data[k].results[rule].hits(question) else "0"
                        for k in chain
                    )
                    self.series[(chain[0][0], rule, question, status)] += 1

    def widths(self, q: Query, leg: Link, metrics: tuple[str, ...]) -> None:
        """Compare A, B at A's width and unconstrained C separately."""
        before, after, a, c = leg
        group = growth(a.pos, c.pos)
        old_width = c.forced[before]
        for name in (*RULES, *LITERAL):
            x = a.results[name]
            y = c.results[name]
            if name in LITERAL:
                if a.pos.width == c.pos.width and y.answer != old_width[name].answer:
                    raise ValueError("Same width, different new evidence")
                if group in {"absent", "same_sites"} and x.answer != y.answer:
                    raise ValueError("Same sites, different winner")
            for metric in selected(name, metrics):
                key = (before, after, name, metric)
                self.by_width[(*key, group)].note(q.o.page, x, y, metric)
                if name in RULES:
                    route = (*key, a.sources[name], c.sources[name])
                    self.origins[route].note(q.o.page, x, y, metric)
                    continue
                b = old_width[name]
                self.decompose[(*key, "votes")].note(q.o.page, x, b, metric)
                self.decompose[(*key, "width")].note(q.o.page, b, y, metric)
                pattern = "".join("1" if v.hits(metric) else "0" for v in (x, b, y))
                self.combinations[(*key, group, pattern)] += 1

    def observe(self, q: Query, data: dict[str, Ballot]) -> None:
        """Assess paired increases before pooling unrelated gains and losses."""
        self.accuracy(q, data)
        self.methods(q, data)
        self.progression(q, data)
        metrics = q.metrics
        for before, after in GROWTH:
            a, b = data[before], data[after]
            for method, v in a.results.items():
                questions = metrics if q.long else selected(method, metrics)
                for metric in questions:
                    key = (before, after, method, metric)
                    self.ordered[key].note(q.o.page, v, b.results[method], metric)
            if not q.long and before in b.forced:
                self.widths(q, Link(before, after, a, b), metrics)

    def verify(self) -> None:
        """Check all attached cells independently against the overall contrasts."""
        for key, entry in self.ordered.items():
            before, after, method, metric = key
            entry.close()
            field = {
                "six": "correct6",
                "12": "correct12",
                "24": "correct24",
                "36": "correct36",
                "through": "through36",
            }.get(metric, metric)
            old = getattr(self.totals[(before, method, "all")], field)
            new = getattr(self.totals[(after, method, "all")], field)
            if entry.both + entry.losses != old or entry.both + entry.gains != new:
                raise ValueError(("Counts disagree", key, entry.summary(), old, new))
            if (*key, "votes") in self.decompose:
                first = self.decompose[(*key, "votes")]
                second = self.decompose[(*key, "width")]
                if (
                    first.gains - first.losses + second.gains - second.losses
                    != new - old
                ):
                    raise ValueError(("Decomposition", key))

    def tables(self) -> Iterator[tuple[str, Key, Mapping[Key, Numeric]]]:
        """Keep complete counts even when both methods are wrong."""
        basic = ("before", "after", "method", "metric")
        yield (
            "outcomes",
            ("tag", "method", "scope"),
            {k: asdict(v) for k, v in self.totals.items()},
        )
        yield "positions", ("tag",), {k: asdict(v) for k, v in self.position.items()}
        yield (
            "patterns",
            ("ladder", "method", "metric", "pattern"),
            {k: {"n": v} for k, v in self.series.items()},
        )
        if self.combinations:
            yield (
                "triples",
                (*basic, "change", "pattern"),
                {k: {"n": v} for k, v in self.combinations.items()},
            )
        for name, fields, d in (
            ("increase", basic, self.ordered),
            ("controls", ("tag", "before", "after", "metric"), self.control),
            ("steps", (*basic, "step"), self.decompose),
            ("alignment", (*basic, "change"), self.by_width),
            ("sources", (*basic, "old_source", "new_source"), self.origins),
        ):
            if d:
                yield name, fields, {k: v.summary() for k, v in d.items()}


def write(path: Path, fields: Key, table: Mapping[Key, Numeric]) -> None:
    """Publish an aggregate table with stable row and column order."""
    labels = tuple(next(iter(table.values())))
    with path.open("w", encoding="ascii", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow((*fields, *labels))
        for k, v in sorted(table.items()):
            if labels != tuple(v):
                raise ValueError(k)
            w.writerow((*k, *v.values()))


def report(base: Path, split: str) -> None:
    """Require every size and method before looking at any author text."""
    destination = root(base, split)
    for tag in TAGS:
        check(destination / tag)
    for panel in PANEL:
        start = time.monotonic()
        survey = Survey()
        for i, (q, data) in enumerate(rows(base, split, panel), 1):
            survey.observe(q, data)
            if i % 10000 == 0:
                print(panel, i, round(time.monotonic() - start, 1), "s", flush=True)
        survey.verify()
        for name, fields, table in survey.tables():
            write(destination / f"{panel}.{name}.tsv", fields, table)
        print(panel, "scored", round(time.monotonic() - start, 1), "s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use development for the small rehearsal")
    report(home(pilot=args.pilot), args.split)
