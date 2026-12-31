"""Compare the same numbers of refusals within each passage, keeping controls exact."""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.silence.gates import METHODS

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.inquiries.score import Tables
    from ai.training.inquiries.silence.pairs import Groups, Question


class Group(NamedTuple):
    """A set of questions about one passage with the indicated checks held fixed."""

    name: str
    key: tuple[int | str, ...]


def equal(q: Question) -> Iterator[Group]:
    """Define the comparisons without regard to any outcome."""
    yield Group("passage", ())
    yield Group("matched", q.missed)
    yield Group("length", (*q.missed, q.n))
    yield Group("first", (*q.missed, q.first))
    yield Group("eligible", (*q.missed, q.trial.counts["eligible"]))


class Balance:
    """Keep the exact expectation when distributing a fixed number of refusals."""

    def __init__(self) -> None:
        """Count groups and alternatives, also retaining sign per article."""
        self.counts: Counter[str] = Counter()
        self.expect_gain = Fraction()
        self.expect_loss = Fraction()
        self.difference: dict[int, Fraction] = defaultdict(Fraction)

    def add(self, article: int, values: list[int], declined: list[bool]) -> None:
        """Use 1 for an avoided error, -1 for lost support, 0 for neither."""
        n = len(values)
        k = sum(declined)
        if not n or len(declined) != n:
            raise ValueError("Empty group or missing decision")
        up = values.count(1)
        down = values.count(-1)
        gains = sum(
            reject and v == 1 for v, reject in zip(values, declined, strict=True)
        )
        loss = sum(
            reject and v == -1 for v, reject in zip(values, declined, strict=True)
        )
        gain0 = Fraction(k * up, n)
        loss0 = Fraction(k * down, n)
        c = self.counts
        c["groups"] += 1
        c["n"] += n
        c["refused"] += k
        c["unsupported"] += up
        c["good"] += down
        c["gains"] += gains
        c["losses"] += loss
        c["removed_wrong"] += k - gains - loss
        c["net"] += gains - loss
        open_choice = 0 < k < n
        c["groups_with_choice"] += open_choice
        c["replaceable_refusals"] += k if open_choice else 0
        c["replaceable_questions"] += n if open_choice else 0
        c["different_effects"] += open_choice and len(set(values)) > 1
        self.expect_gain += gain0
        self.expect_loss += loss0
        self.difference[article] += gains - loss - gain0 + loss0

    def finish(self) -> Counter[str]:
        """Publish exact fractions, with separate signs after conditioning."""
        out = self.counts.copy()
        for name, estimate in (
            ("expect_gain", self.expect_gain),
            ("expect_loss", self.expect_loss),
        ):
            out[name + "_num"] = estimate.numerator
            out[name + "_den"] = estimate.denominator
        net = out["net"] - self.expect_gain + self.expect_loss
        if sum(self.difference.values()) != net:
            raise ValueError("Article totals disagree")
        out["change_num"] = net.numerator
        out["change_den"] = net.denominator
        out["articles"] = len(self.difference)
        out["article_up"] = sum(d > 0 for d in self.difference.values())
        out["article_down"] = sum(d < 0 for d in self.difference.values())
        return out


def score(groups: Groups, *, answers: bool) -> Tables:
    """Use either all prompts for permission, or the actual attempts of one writer."""
    bins: dict[tuple[str, ...], Balance] = defaultdict(Balance)
    for (article, _), rows in groups.items():
        sections: dict[Group, list[Question]] = defaultdict(list)
        for q in rows:
            if not answers or q.response:
                for key in equal(q):
                    sections[key].append(q)
        for tag, items in sections.items():
            values = []
            for q in items:
                if not q.answers:
                    values.append(1)
                elif not answers or q.response in q.answers:
                    values.append(-1)
                else:
                    values.append(0)
            for method in METHODS:
                refused = [not q.passed(method) for q in items]
                bins[(tag.name, method)].add(article, values, refused)
    return {k: b.finish() for k, b in bins.items()}
