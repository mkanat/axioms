"""Measure agreement, free writing and paired differences in article order."""

from __future__ import annotations

from dataclasses import dataclass
from math import sqrt
from typing import TYPE_CHECKING

from ai.training.prose.free.metrics import cycle, prefix, repeated

if TYPE_CHECKING:
    from ai.training.prose.free.metrics import Result


class Match:
    """Keep the same conventions across six-position and free writing trials."""

    __slots__ = (
        "again",
        "answer",
        "correct",
        "depth",
        "exact",
        "offered",
        "period",
        "target",
        "whole",
    )

    def __init__(self, goal: Result, answer: Result) -> None:
        """Mark just the shared opening, through a possible matching End."""
        self.answer = answer
        self.whole = goal == answer
        self.target = len(goal.words)
        self.offered = answer.through
        self.depth = prefix(goal.through, self.offered)
        self.correct = min(self.depth, self.target)
        self.exact = answer.stop == "End" and self.whole
        self.again = repeated(answer.words)
        self.period = bool(cycle(answer.words))

    def hits(self, question: str) -> bool:
        """Answer a paired question about this particular draft."""
        if question == "next":
            return self.depth > 0
        if question == "through6":
            return self.depth >= 6 or self.whole
        if question == "through":
            return self.whole
        if question == "repeat":
            return self.again
        if question == "period":
            return self.period
        if question in {"six", "12", "24", "36"}:
            return self.correct >= (6 if question == "six" else int(question))
        raise ValueError(question)


@dataclass(slots=True)
class Totals:
    """Expose all opportunities including silence and stops."""

    n: int = 0
    next: int = 0
    n1: int = 0
    correct1: int = 0
    wanted_now: int = 0
    immediate: int = 0
    correct_now: int = 0
    n6: int = 0
    correct6: int = 0
    short: int = 0
    correct_short: int = 0
    through6: int = 0
    n12: int = 0
    correct12: int = 0
    through12: int = 0
    n24: int = 0
    correct24: int = 0
    through24: int = 0
    n36: int = 0
    correct36: int = 0
    through36: int = 0
    wanted_end: int = 0
    ended: int = 0
    right_length: int = 0
    exact_end: int = 0
    limit: int = 0
    abstain: int = 0
    words: int = 0
    matching_words: int = 0
    repeat: int = 0
    period: int = 0
    repeat_at_limit: int = 0
    period_at_limit: int = 0

    def note(self, goal: Result, row: Match, *, long: bool) -> None:
        """Keep eligibility distinct from agreements through early endings."""
        self.n += 1
        self.next += row.depth > 0
        target = row.target
        answer = row.answer
        legal = answer.stop == "End"
        count = len(answer.words)
        stopped = legal and not count
        self.n1 += target > 0
        self.correct1 += row.correct > 0
        self.wanted_now += not target
        self.immediate += stopped
        self.correct_now += stopped and not target
        self.n6 += target >= 6
        self.correct6 += row.correct >= 6
        self.short += target < 6
        self.correct_short += target < 6 and row.exact
        self.through6 += row.depth >= 6 or row.whole
        self.wanted_end += goal.stop == "End"
        self.ended += legal
        self.right_length += legal and goal.stop == "End" and count == target
        self.exact_end += row.exact
        capped = answer.stop == "limit"
        self.limit += capped
        self.abstain += answer.stop == "abstain"
        self.words += count
        self.matching_words += row.correct
        if long:
            self.n12 += target >= 12
            self.correct12 += row.correct >= 12
            self.through12 += row.depth >= 12 or row.whole
            self.n24 += target >= 24
            self.correct24 += row.correct >= 24
            self.through24 += row.depth >= 24 or row.whole
            self.n36 += target >= 36
            self.correct36 += row.correct >= 36
            self.through36 += row.depth >= 36 or row.whole
            self.repeat += row.again
            self.period += row.period
            self.repeat_at_limit += row.again and capped
            self.period_at_limit += row.period and capped


class Pair:
    """Collect repeated positions from the same article before estimating spread."""

    def __init__(self) -> None:
        """Start immediately before article zero."""
        self.n = self.both = self.gains = self.losses = self.different = 0
        self.articles = self.positive = self.negative = self.largest = 0
        self.nn = self.dd = self.dn = 0
        self.page = -1
        self.delta = self.local = 0

    def close(self) -> None:
        """Release a complete article after taking its three moments."""
        if not self.local:
            return
        d = self.delta
        m = self.local
        self.articles += 1
        self.positive += d > 0
        self.negative += d < 0
        self.largest = max(self.largest, abs(d))
        self.dd += d * d
        self.nn += m * m
        self.dn += d * m
        self.delta = self.local = 0

    def note(self, page: int, old: Match, new: Match, question: str) -> None:
        """Count only positions on which this question is applicable."""
        if page != self.page:
            if page < self.page:
                raise ValueError("Unordered articles")
            self.close()
            self.page = page
        a, b = old.hits(question), new.hits(question)
        self.n += 1
        self.local += 1
        self.delta += b - a
        self.gains += b and not a
        self.losses += a and not b
        self.both += a and b
        if question == "next":
            self.different += old.offered[:1] != new.offered[:1]
        elif question in {"through6", "six", "12", "24"}:
            stop = 6 if question in {"through6", "six"} else int(question)
            self.different += old.offered[:stop] != new.offered[:stop]
        else:
            self.different += old.answer != new.answer

    def summary(self) -> dict[str, int | str]:
        """Return a difference and its article-based standard error in percentage points."""
        self.close()
        n = self.n
        a = self.articles
        if not n or self.different < self.gains + self.losses:
            raise ValueError("Inconsistent pair")
        p = (self.gains - self.losses) / n
        variance = self.dd - 2 * p * self.dn + p * p * self.nn
        se = f"{100 * sqrt(max(0, variance) * a / (a - 1)) / n:.6f}" if a >= 2 else ""
        return {
            "n": n,
            "different": self.different,
            "both": self.both,
            "gain": self.gains,
            "loss": self.losses,
            "neither": n - self.both - self.gains - self.losses,
            "net": self.gains - self.losses,
            "points": f"{100 * p:.6f}",
            "se": se,
            "articles": a,
            "positive": self.positive,
            "negative": self.negative,
            "tied": a - self.positive - self.negative,
            "largest_abs": self.largest,
        }
