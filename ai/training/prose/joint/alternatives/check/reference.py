"""Form actual article sets, take set differences and recount each pilot unit."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.alternatives.check.replay import Cut, View

if TYPE_CHECKING:
    from collections.abc import Callable, Hashable, Iterable, Iterator, Sequence

    from ai.training.prose.joint.alternatives.check.replay import (
        Paragraph,
        Trial,
        Words,
    )

type Key = tuple[int, str, str, str, int, str]
type Table = dict[Key, tuple[int, ...]]
type Votes = tuple[bool, bool]
GROUPS = ("miss", "repeated_miss", "new_miss", "letters_miss")


class Decision(NamedTuple):
    """A changed request at which neither answer recovered the author's reply."""

    context: Words
    page: int
    before: int
    after: int

    def enough(self, minimum: int) -> Votes:
        """Return the two authorship tests for this decision."""
        return self.before >= minimum, self.after >= minimum


def tally(votes: Iterable[Votes]) -> tuple[int, ...]:
    """Count both ballots, separating joint-only and literal-only support."""
    pairs = Counter(votes)
    loss = pairs[(True, False)]
    gain = pairs[(False, True)]
    both = pairs[(True, True)]
    return pairs.total(), both + loss, both + gain, gain, loss


def collapse(
    rows: Sequence[Decision], minimum: int, by: Callable[[Decision], Hashable]
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """Handle first and any observations independently in request order."""
    groups: dict[Hashable, list[Votes]] = defaultdict(list)
    for item in rows:
        groups[by(item)].append(item.enough(minimum))

    def ever(values: Sequence[Votes]) -> Votes:
        return any(a for a, _ in values), any(b for _, b in values)

    return (
        tally(values[0] for values in groups.values()),
        tally(ever(values) for values in groups.values()),
    )


def score(rows: Sequence[Decision], minimum: int) -> dict[str, tuple[int, ...]]:
    """Keep the same choices for every change of counting unit."""
    counts = Counter(r.context for r in rows)
    omit = {context for context, _ in counts.most_common(3)}
    pairs = collapse(rows, minimum, lambda d: (d.context, d.page))
    contexts = collapse(rows, minimum, lambda d: d.context)
    articles = collapse(rows, minimum, lambda d: d.page)
    return {
        "cuts": tally(d.enough(minimum) for d in rows),
        "first_pair": pairs[0],
        "first_context": contexts[0],
        "first_article": articles[0],
        "any_pair": pairs[1],
        "any_context": contexts[1],
        "any_article": articles[1],
        "omit_three": tally(d.enough(minimum) for d in rows if d.context not in omit),
    }


def positions(
    rows: Sequence[Paragraph], trials: Sequence[Trial], view: View
) -> dict[Words, list[Cut]]:
    """Read every paragraph, retaining positions with a relevant visible context."""
    keys: dict[Words, list[Cut]] = {t.cut.context(five=view.five): [] for t in trials}
    keys.pop((), None)
    for row in rows:
        for n in range(1, len(row.words) + 1):
            site = Cut(row, n)
            key = site.context(five=view.five)
            if key in keys and site.reply(view.horizon):
                keys[key].append(site)
    return keys


def contributors(
    matches: Sequence[Cut], origin: Cut, scope: str, horizon: int
) -> tuple[dict[Words, set[int]], dict[Words, set[int]]]:
    """List the actual sets of outside article numbers for every reply."""
    prefix = origin.context(five=False)
    by_reply: dict[Words, set[int]] = defaultdict(set)
    full: dict[Words, set[int]] = defaultdict(set)
    for site in matches:
        page = site.row.page
        if page == origin.row.page or (scope == "clear" and not site.row.clear):
            continue
        answer = site.reply(horizon)
        by_reply[answer].add(page)
        if site.context(five=False) == prefix:
            full[answer].add(page)
    return by_reply, full


def measures(
    trial: Trial,
    matches: Sequence[Cut],
    view: View,
    labels: set[int],
    scope: str,
) -> Iterator[tuple[str, str, Decision]]:
    """Remove any contributing article with a complete-opening match."""
    name = "five" if view.five else "whole"
    scope_clear = scope == "clear"
    origin = trial.cut
    displayed = origin.context(five=view.five)
    old, new, author = view.old(trial), trial.proposed, origin.reply(view.horizon)
    if not author or author in {old, new} or new == old:
        return
    if scope_clear and not origin.row.clear:
        return
    by_reply, full = contributors(matches, origin, scope, view.horizon)
    take = (
        True,
        bool(by_reply),
        trial.literal.width < len(displayed),
        labels.issuperset((*old, *new, *author)),
    )
    before = by_reply[old]
    after = by_reply[new]
    base = Decision(displayed, origin.row.page, len(before), len(after))
    outside = Decision(
        displayed, origin.row.page, len(before - full[old]), len(after - full[new])
    )
    for group, keep in zip(GROUPS, take, strict=True):
        if keep:
            yield name, group, base
            if view.five:
                yield "five_only", group, outside


def calculate(
    rows: Sequence[Paragraph], trials: Sequence[Trial], labels: set[int], h: int
) -> Table:
    """Enumerate all conditions, including the cells with no eligible request."""
    table: Table = {}
    for view in (View(h, five=False), View(h, five=True)):
        sites = positions(rows, trials, view)
        for scope in ("all", "clear"):
            lists: dict[tuple[str, str], list[Decision]] = defaultdict(list)
            for trial in trials:
                key = trial.cut.context(five=view.five)
                if not key:
                    continue
                for name, group, decision in measures(
                    trial, sites[key], view, labels, scope
                ):
                    lists[(name, group)].append(decision)
            kinds = ("five", "five_only") if view.five else ("whole",)
            for kind, group, minimum in product(kinds, GROUPS, (1, 2)):
                units = score(lists[(kind, group)], minimum)
                for unit, result in units.items():
                    table[(h, kind, scope, group, minimum, unit)] = result
    return table
