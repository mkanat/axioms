"""Count exact positional recoveries from Start or any supplied description prefix."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from math import fsum
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from ai.training.descriptions.checks.exposure import Words
    from ai.training.descriptions.checks.ledger import Answer, Page


class Trial(NamedTuple):
    """Precompute exact events once for every applicable panel."""

    article: int
    remaining: int
    state: str
    immediate: bool
    right_end: bool
    first: bool
    two: bool
    three: bool
    six: bool
    exact: bool
    changed: bool
    win1: bool
    lose1: bool
    win: bool
    loss: bool


def compare(page: Page, k: int, a: Answer, b: Answer) -> Trial:
    """No matching prefix, however long, substitutes for actually writing End."""
    ref = page.label[k:]
    n = len(ref) if page.label else -1
    first = ref[0] if ref else ""
    reached = b.state == "end"
    hit1 = n >= 0 and b.first() == first
    hit = n >= 0 and b.matches(ref)
    x = n >= 0 and a.first() == first
    y = n >= 0 and a.matches(ref)
    return Trial(
        page.ordinal,
        n,
        b.state,
        reached and not b.words,
        reached and len(b.words) == n,
        hit1,
        n >= 2 and b.words[:2] == ref[:2],
        n >= 3 and b.words[:3] == ref[:3],
        n >= 6 and b.words[:6] == ref[:6],
        hit,
        a != b,
        hit1 and not x,
        x and not hit1,
        hit and not y,
        y and not hit,
    )


@dataclass(slots=True)
class Totals:
    """Keep signed differences and both denominators, including unavailable cases."""

    n: int = 0
    pages: int = 0
    scored: int = 0
    real: int = 0
    n2: int = 0
    n3: int = 0
    n6: int = 0
    end: int = 0
    limited: int = 0
    passed: int = 0
    immediate: int = 0
    right_end: int = 0
    right_stop: int = 0
    first: int = 0
    two: int = 0
    three: int = 0
    six: int = 0
    exact: int = 0
    changed: int = 0
    win1: int = 0
    lose1: int = 0
    win: int = 0
    loss: int = 0
    up: int = 0
    down: int = 0
    _article: int = -1
    _net: int = 0
    _positive: list[int] = field(default_factory=list)

    def _finish(self) -> None:
        self.up += self._net > 0
        self.down += self._net < 0
        if self._net > 0:
            self._positive.append(self._net)
        self._net = 0

    def add(self, t: Trial) -> None:
        """Read in order of article and then cut."""
        if t.article != self._article:
            if t.article < self._article:
                raise ValueError("Unordered articles")
            self._finish()
            self._article = t.article
            self.pages += 1
        self.n += 1
        self.scored += t.remaining >= 0
        self.real += t.remaining >= 1
        self.n2 += t.remaining >= 2
        self.n3 += t.remaining >= 3
        self.n6 += t.remaining >= 6
        self.end += t.state == "end"
        self.limited += t.state == "limit"
        self.passed += t.state == "pass"
        self.immediate += t.immediate
        self.right_end += t.right_end
        self.right_stop += t.remaining == 0 and t.first
        self.first += t.first
        self.two += t.two
        self.three += t.three
        self.six += t.six
        self.exact += t.exact
        self.changed += t.changed
        self.win1 += t.win1
        self.lose1 += t.lose1
        self.win += t.win
        self.loss += t.loss
        self._net += t.win - t.loss

    def close(self) -> dict[str, int]:
        """Check nested outcomes and return only reported fields."""
        self._finish()
        if self.end + self.limited + self.passed != self.n or not (
            self.exact <= self.right_end <= self.scored <= self.n
            and self.exact <= self.first <= self.scored
            and self.six <= self.three <= self.two <= self.first
            and self.up <= self.win <= self.exact
            and self.down <= self.loss <= self.scored - self.exact
        ):
            raise ValueError("Inconsistent totals")
        out = {k: getattr(self, k) for k in self.__slots__ if not k.startswith("_")}
        out["net_without_ten"] = (
            self.win - self.loss - sum(sorted(self._positive, reverse=True)[:10])
        )
        return out


class Concentration:
    """Show how repeated wordings affect the apparent difficulty of writing."""

    def __init__(self) -> None:
        """Use the entire case-folded row as the identity for this check."""
        self.wanted: Counter[Words] = Counter()
        self.sent: Counter[Words] = Counter()
        self.exact: Counter[Words] = Counter()

    def add(self, p: Page, k: int, b: Answer, t: Trial) -> None:
        """Each distinct label contributes equally to the macro comparison."""
        self.wanted[p.label] += 1
        if b.state == "end":
            self.sent[p.label[:k] + b.words] += 1
        if t.exact:
            self.exact[p.label] += 1

    def report(self) -> dict[str, int | str]:
        """Exclude the largest contributors as a descriptive sensitivity."""
        n = len(self.wanted)
        value = fsum(self.exact[k] / v for k, v in self.wanted.items())
        return {
            "forms": n,
            "forms_hit": len(self.exact),
            "equally_weighted": f"{value / n:.9f}" if n else "",
            "distinct_finished": len(self.sent),
            "top_ten_finished": sum(n for _, n in self.sent.most_common(10)),
            "exact_except_best_ten": self.exact.total()
            - sum(n for _, n in self.exact.most_common(10)),
        }
