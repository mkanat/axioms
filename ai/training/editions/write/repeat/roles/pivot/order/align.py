"""Compare earlier and later positions within the same complete source."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from ai.training.editions.write.repeat.cases import Question
    from ai.training.editions.write.repeat.roles.pivot.origins import Cut, Intervals

METHODS = ("both", "former", "left", "right", "either", "last", "presence")


class Match(NamedTuple):
    """Two different Masses that can share some immediate context."""

    a: Cut
    b: Cut
    left: int
    right: int

    @classmethod
    def measure(cls, q: Question, u: Cut, v: Cut) -> Match:
        """Read in each direction without reaching the opposite proposed center."""
        i, j = q.j - u.d, q.j - v.d
        left = right = 0
        while (
            i - left - 1 > q.i
            and j - left - 1 > i
            and q.x[i - left - 1] == q.x[j - left - 1]
        ):
            left += 1
        while (
            j + right + 1 < q.j
            and i + right + 1 < j
            and q.x[i + right + 1] == q.x[j + right + 1]
        ):
            right += 1
        return cls(u, v, left, right)

    def score(self, method: str) -> tuple[int, int, int, int]:
        """Prefer shared strings on both sides and then locations near the new choice."""
        lft, rgt = self.left, self.right
        if method in {"both", "former"}:
            return (min(lft, rgt), lft + rgt, -self.b.d, -self.a.d)
        count = {"left": lft, "right": rgt, "either": lft + rgt}
        return count[method], 0, -self.b.d, -self.a.d


def choose(matches: list[Match], method: str) -> Cut | None:
    """Read either the later or earlier position from the best alignment."""
    best = max(matches, key=lambda t: t.score(method), default=None)
    if best is None or best.score(method)[0] == 0:
        return None
    return best.a if method == "former" else best.b


def positions(q: Question, sources: Intervals) -> list[Cut]:
    """Keep the eligible earlier origins without ranking them by coverage."""
    cuts = [sources.cut(q.x, k, q.j) for k in range(q.i + 1, q.j - 2)]
    return [
        c
        for c in cuts
        if c.p.isalpha() and c.e.isalpha() and c.g >= 0 and c.coverage >= 2
    ]


def rarity(sources: Intervals) -> int:
    """Identify the class preferred immediately after fewer distinct words."""
    pref = [sources.group(p) for p in sources.adjacent if p.isalpha()]
    return int(pref.count(1) < pref.count(0))


def predict(q: Question, sources: Intervals, rare: int) -> list[tuple[int, int]]:
    """Return only the selected aligned group and its source position."""
    cuts = positions(q, sources)
    matches = [
        Match.measure(q, u, v)
        for i, v in enumerate(cuts)
        for u in cuts[:i]
        if u.p != v.p
    ]
    votes = []
    for method in METHODS:
        if method == "presence":
            votes.append((1 - rare if any(c.g == rare for c in cuts) else rare, -1))
            continue
        chosen = (
            (cuts[-1] if cuts else None)
            if method == "last"
            else choose(matches, method)
        )
        if chosen is None:
            votes.append((-1, -1))
        else:
            votes.append((sources.short[chosen.e].distinct(chosen.g), q.j - chosen.d))
    return votes
