"""Check information carried by gaps and recover a specific article within a role."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
from fractions import Fraction
from math import lcm
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading import placement, roles, unshared
from ai.training.simple.reading.corpus import DATA, SPLITS, rank
from ai.training.simple.reading.record import digest, report, save, tsv

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.simple.reading.placement import Issue
    from ai.training.simple.reading.roles import Article, Context, Matrix
    from ai.training.simple.reading.unshared import Opening


OUT = DATA / "gaps"
CLUES = frozenset({"olympic", "olympics", "olympian", "olympians"})
SHAPES = ("slots", "counts")
POINTS = ("difference", "sign", "relative")
GAPS = tuple(f"{s}_{p}" for s in SHAPES for p in POINTS)
CHECKS = ("slots_relative", "counts_relative")
METHODS = ("A", unshared.MAIN, "anywhere", "occupancy")
EXTRA = ("swapped", "mirror")
type Shape = tuple[int, ...]
type Cell = tuple[Shape, Shape]
type Scores = tuple[Fraction, Fraction, Fraction, Fraction]


def marked(q: Article) -> bool:
    """Restrict the post hoc topic indicator to exact case-folded Masses."""
    return not CLUES.isdisjoint(
        unshared.vocabulary(q.prompts) | unshared.vocabulary(q.sources)
    )


def shape(context: Context, mode: str) -> Shape:
    """Forget every visible Mass after the disjoint mask has been applied."""
    if mode == "counts":
        before = sum(d < 0 for d, _ in context)
        return before, len(context) - before
    if mode == "slots":
        return tuple(d for d, _ in context)
    raise ValueError(mode)


@dataclass(slots=True)
class Pattern:
    """Tally a description of two sets of gaps once per supporting article."""

    shape: str
    yes: Counter[Cell] = field(default_factory=Counter)
    no: Counter[Cell] = field(default_factory=Counter)

    def add(self, q: Opening, answer: int) -> None:
        """Keep both collections of sets fixed while exchanging their alignment."""
        prompts = [shape(row, self.shape) for row in q.prompts]
        sources = [shape(row, self.shape) for row in q.sources]
        self.yes.update({(p, sources[i ^ answer]) for i, p in enumerate(prompts)})
        self.no.update({(p, sources[1 ^ i ^ answer]) for i, p in enumerate(prompts)})

    def compare(self, left: Context, right: Context, mode: str) -> Fraction:
        """Use an exact comparison so two equivalent fractions always tie."""
        key = (shape(left, self.shape), shape(right, self.shape))
        a, b = self.yes[key], self.no[key]
        if mode == "difference":
            return Fraction(a - b)
        if mode == "sign":
            return Fraction((a > b) - (a < b))
        if mode == "relative":
            return Fraction(a - b, a + b) if a + b else Fraction()
        raise ValueError(mode)

    def matrix(self, q: Opening, mode: str) -> Scores:
        """Allow an empty window to supply evidence of its own."""
        a, b = q.prompts
        x, y = q.sources
        return (
            self.compare(a, x, mode),
            self.compare(a, y, mode),
            self.compare(b, x, mode),
            self.compare(b, y, mode),
        )


def integers(values: Scores) -> Matrix:
    """Use one common positive scale per complete decision."""
    a, b, c, d = values
    k = lcm(*(v.denominator for v in values))
    return int(k * a), int(k * b), int(k * c), int(k * d)


def diagnostic(item: Article, question: Issue, patterns: dict[str, Pattern]) -> None:
    """Add only diagnostic alternatives to the recorded placement decisions."""
    q = unshared.project(item)
    question.marks.add("olympic" if marked(item) else "other")
    if not marked(item) and q.nonempty == 4:
        question.marks.add("other_four")
    for pattern in patterns.values():
        for mode in POINTS:
            question.scores[pattern.shape + "_" + mode] = integers(
                pattern.matrix(q, mode)
            )
    yes = any(w == "olympics" for _, w in q.sources[1])
    question.scores["one_word"] = (0, 1, 1, 0) if yes else (1, 0, 0, 1)


def sections(issues: list[Issue]) -> Iterator[tuple[str, list[Issue]]]:
    """Keep the article and dyad reports in their own groups."""
    for tag in sorted({m for q in issues for m in q.marks}):
        if tag not in {"fresh", "fresh_four"}:
            yield tag, [q for q in issues if tag in q.marks]


def own_results(issues: list[Issue]) -> tuple[str, str]:
    """Evaluate the controls against A and the enlarged table separately."""
    scores = []
    changes = []
    for tag, rows in sections(issues):
        for rule in ("A", unshared.MAIN, "occupancy", "one_word", *GAPS):
            scores.append(("sum", tag, rule, *placement.accuracy(rows, rule, "sum")))
        for target in ("A", unshared.MAIN):
            for control in ("occupancy", "one_word", *CHECKS):
                before = (control, "sum")
                after = (target, "sum")
                changes.append(
                    (tag, *before, *after, *placement.change(rows, before, after))
                )
    return tsv(placement.RATES, scores), tsv(placement.CHANGES, changes)


class Couple(NamedTuple):
    """Give two distinct pages the same orientation and a common spelling mask."""

    left: Opening
    right: Opening
    crossed: int
    subject: bool

    def decide(self, method: Scorer, measure: str) -> Matrix:
        """Try both article pairings under the common disclosed role alignment."""

        def value(one: Opening, two: Opening) -> Fraction:
            a, b, c, d = method.matrix(one._replace(sources=two.sources))
            yes, no = (b + c, a + d) if self.crossed else (a + d, b + c)
            return yes if measure == "support" else yes - no

        x, y = self.left, self.right
        return integers((value(x, x), value(x, y), value(y, x), value(y, y)))

    def trial(self) -> Issue:
        """Measure the two pages as one paired comparison."""
        question = placement.Issue(0, second=True)
        question.marks.add("olympic" if self.subject else "other")
        question.marks.add("reversed" if self.crossed else "ordinary_order")
        if self.left.nonempty + self.right.nonempty == 8:
            question.marks.add("eight")
            if not self.subject:
                question.marks.add("other_eight")
        return question


class Scorer(NamedTuple):
    """Return exact scores for signed word and bare-position comparisons."""

    name: str
    data: unshared.Table | Pattern
    mode: str

    def matrix(self, q: Opening) -> Scores:
        """Preserve differences of magnitudes across the four pairings."""
        if isinstance(self.data, Pattern):
            return self.data.matrix(q, self.mode)
        a, b, c, d = self.data.matrix(q, self.mode)
        return Fraction(a), Fraction(b), Fraction(c), Fraction(d)


def pair(x: Article, y: Article) -> Couple:
    """Suppress a shared spelling even if it links two unrelated articles."""
    prompts = unshared.vocabulary(x.prompts) | unshared.vocabulary(y.prompts)
    sources = unshared.vocabulary(x.sources) | unshared.vocabulary(y.sources)
    shared = prompts & sources

    def mask(q: Article) -> Opening:
        def project(row: Context) -> Context:
            return tuple((d, w) for d, w in row if w.isalpha() and w not in shared)

        a, b = q.prompts
        c, d = q.sources
        removed = sum(w in shared for row in (a, b, c, d) for _, w in row)
        return unshared.Opening(
            q.who, (project(a), project(b)), (project(c), project(d)), removed
        )

    if x.crossed != y.crossed or marked(x) != marked(y) or x.who == y.who:
        raise ValueError("Invalid partner")
    return Couple(mask(x), mask(y), x.crossed, marked(x))


def pairs(articles: list[Article]) -> list[Couple]:
    """Form disjoint pairs once without regard to any tally or placement result."""
    groups: dict[tuple[int, bool], list[Article]] = {}
    for q in sorted(articles, key=lambda row: rank("partner", row.who.code())):
        groups.setdefault((q.crossed, marked(q)), []).append(q)
    return [
        pair(group[i], group[i + 1])
        for group in groups.values()
        for i in range(0, len(group) - 1, 2)
    ]


def scorers(
    known: list[Article],
    hidden: list[Article],
    patterns: dict[str, Pattern],
) -> Iterator[Scorer]:
    """Reuse the observed correspondence tables without soliciting more judgments."""
    resolved = {q.who: m for q in hidden if (m := unshared.unordered(q)) is not None}
    for shape_name, pattern in patterns.items():
        yield Scorer(shape_name + "_relative", pattern, "relative")
    for method in METHODS:
        data = unshared.choices(method, known, hidden, resolved)
        yield Scorer(method, data, "primary")
        if method == unshared.MAIN:
            for mode in EXTRA:
                yield Scorer(mode, data, mode)
        del data


def cross_results(decisions: dict[str, list[Issue]]) -> tuple[str, str]:
    """Keep joint wins against another article apart from the original role task."""
    outcomes = []
    changes = []
    for measure, issues in decisions.items():
        for tag, items in sections(issues):
            for mode in ("sum", "strict"):
                for name in (*METHODS, *EXTRA, *CHECKS):
                    per_article = [q.grade(name, mode) for q in items]
                    outcomes.append(
                        (
                            measure,
                            tag,
                            mode,
                            name,
                            len(items),
                            *placement.stats(per_article),
                        )
                    )
                for other in ("A", "occupancy", "anywhere", *CHECKS):
                    first = (other, mode)
                    second = (unshared.MAIN, mode)
                    changes.append(
                        (
                            measure,
                            tag,
                            *first,
                            *second,
                            *placement.change(items, first, second)[:-2],
                        )
                    )
    header = "measure group mode method n win tie loss rate"
    change_header = "measure " + placement.CHANGES.removesuffix(" equal_delta equal_se")
    return tsv(header, outcomes), tsv(change_header, changes)


def publish(
    parts: list[str],
    known: list[Article],
    hidden: list[Article],
    *,
    verify: bool,
) -> None:
    """Report both retrospective diagnostics with explicit units and masks."""
    patterns = {name: Pattern(name) for name in SHAPES}
    for q in known:
        for tally in patterns.values():
            tally.add(unshared.project(q), q.crossed)
    groups = {}
    matrices = {}
    for part in parts:
        sample = placement.masked_inventory(part, hidden, set())
        placement.attach(sample, unshared.OUT / f"{part}.tsv", training=False)
        chosen = unshared.pages(part)
        for item in chosen:
            diagnostic(item, sample.items[item.who.row], patterns)
        scores, changes = own_results(list(sample.items.values()))
        report(part, "gaps.tsv", scores, verify=verify)
        report(part, "gaps_changes.tsv", changes, verify=verify)
        groups[part] = pairs(chosen)
        matrices[part] = {
            m: [p.trial() for p in groups[part]] for m in ("support", "margin")
        }
        print(part, len(chosen), len(groups[part]), flush=True)
        del sample
    for rule in scorers(known, hidden, patterns):
        for part in parts:
            for measure, questions in matrices[part].items():
                for couple, trial in zip(groups[part], questions, strict=True):
                    trial.scores[rule.name] = couple.decide(rule, measure)
        print(rule.name, flush=True)
        del rule
    for part in parts:
        result, diffs = cross_results(matrices[part])
        report(part, "partners.tsv", result, verify=verify)
        report(part, "partners_changes.tsv", diffs, verify=verify)
        ledger = OUT / f"{part}.tsv"
        content = tsv(
            "left right reversed olympic nonempty measure rule a b c d",
            partner_rows(groups[part], matrices[part]),
        )
        save(ledger, content, verify=verify)
        report(part, "partners.sha256", digest([ledger]), verify=verify)


def partner_rows(
    cases: list[Couple], trials: dict[str, list[Issue]]
) -> Iterator[Iterable[object]]:
    """Keep disjoint pair IDs and all integer decision matrices for independent replay."""
    for measure, batch in trials.items():
        for pair_, case in zip(cases, batch, strict=True):
            x, y = pair_.left, pair_.right
            for method, values in case.scores.items():
                yield (
                    x.who.row,
                    y.who.row,
                    pair_.crossed,
                    int(pair_.subject),
                    x.nonempty + y.nonempty,
                    measure,
                    method,
                    *values,
                )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("parts", nargs="+", choices=SPLITS)
    cli.add_argument("--verify", action="store_true")
    args = cli.parse_args()
    publish(args.parts, *roles.train(), verify=args.verify)
