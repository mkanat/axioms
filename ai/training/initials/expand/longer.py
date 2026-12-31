"""Re-center on spellings in articles where the short Mass is entirely absent."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.expand.catalog import COLLECTIONS
from ai.training.initials.expand.continuation import Support, best, contexts

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.initials.expand.align import Origins, Reading
    from ai.training.initials.expand.context import Prompt
    from ai.training.initials.expand.continuation import Counts, Direct
    from ai.training.initials.expand.observe import Form


class Place(NamedTuple):
    """Record how far the attested left positions reach, and what came next."""

    width: int
    counts: Counts

    def change(self, prior: Place, word: str) -> str:
        """Require a match to more left positions and no direct support for word."""
        if self.width > prior.width and not self.counts[word]:
            return best(self.counts, word)
        return word


class Longer:
    """Compare counts with the longer name as origin."""

    def __init__(self, queries: Sequence[Prompt]) -> None:
        """Store every needed column and preserve which spelling supplied it."""
        self.pooled: dict[Form, Counts] = {
            c: Counter() for q in queries for c in contexts(q.local(3))
        }
        self.placed: dict[Form, Counts] = {c: Counter() for c in self.pooled}
        self.group: dict[str, dict[Form, Counts]] = defaultdict(
            lambda: defaultdict(Counter[str])
        )
        self.last = -1
        self.seen: set[tuple[Form, str]] = set()

    def add(self, page: int, full: str, left: Form, right: str) -> None:
        """Each page can contribute at most once to any particular full name."""
        if page < self.last:
            raise ValueError("Unordered articles")
        if page != self.last:
            self.last = page
            self.seen.clear()
        group = self.group[full]
        for p in contexts(left):
            if p not in self.pooled:
                break
            if (p, right) not in self.seen:
                self.seen.add((p, right))
                self.pooled[p][right] += 1
            group[p][right] += 1
            self.placed[p][full] += 1

    def confirm(self, q: Prompt, origins: Origins, reading: Reading) -> dict[str, str]:
        """Check whether the proposed longer Mass has occupied these same positions."""
        choices = reading.choices
        placed = self.placed[()]
        both = 0
        for p in contexts(q.local(3)):
            if p and max(self.placed[p].values(), default=0) >= 2:
                placed = self.placed[p]
                both = 0
                for name, count in placed.items():
                    if count >= 2:
                        both |= origins.represented[name] & reading.pages
        return {
            "volume": best(self.placed[()], choices["common"]),
            "position": best(placed, choices["common"]),
            "confirmed": origins.pick(both) if both else choices["align"],
        }

    def select(self, q: Prompt, name: str | None) -> Place:
        """Apply the same repeated-follower condition as for the raw short form."""
        table = self.pooled if name is None else self.group[name]
        result = Place(0, table[()])
        for c in contexts(q.local(3)):
            if c and c in table and max(table[c].values(), default=0) >= 2:
                result = Place(len(c), table[c])
        return result


def load(
    first: str, catalog: dict[int, tuple[str, str]], queries: dict[str, list[Prompt]]
) -> dict[str, Longer]:
    """Read every training witness that can possibly supply a requested origin."""
    gather = {short: Longer(values) for short, values in queries.items()}
    with (COLLECTIONS / (first + ".tsv")).open(encoding="utf-8") as stream:
        for line in stream:
            i, page, _, _, left, right = line.rstrip("\n").split("\t")
            x, form = catalog[int(i)]
            if x in gather:
                gather[x].add(
                    int(page), form, tuple(left.casefold().split()), right.casefold()
                )
    return gather


def short(q: Prompt, direct: Direct) -> Place:
    """Recover the ordinary choice's extent, including any fallback to first uses."""
    prior = direct.votes(q).ordinary
    width = max(
        len(c)
        for c in contexts(q.local(3))
        if any(v is prior for v in direct.columns[c])
    )
    return Place(width, prior)


def projected(
    q: Prompt, data: Longer, direct: Direct, forms: dict[str, str]
) -> dict[str, str]:
    """Compare literal transfer, tiebreaks and only extending a matching interval."""
    x = short(q, direct)
    ordinary = best(x.counts, "")
    favoured = Support(x.counts, ordinary)
    results: dict[str, str] = {}
    for key, form in (
        ("all", None),
        ("top", forms["common"]),
        ("read", forms["align"]),
        ("mixed", forms["rotate"]),
        ("matched", forms["position"]),
        ("both", forms["confirmed"]),
    ):
        pos = data.select(q, form)
        results["full_" + key] = best(pos.counts, ordinary)
        results["closer_" + key] = pos.change(x, ordinary)
        results["ties_" + key] = favoured.tied(pos.counts)
    return results
