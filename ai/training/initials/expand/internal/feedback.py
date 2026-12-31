"""Apply the same one-to-keep, two-to-change check in both directions."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.expand.align import Origins, local, strongest, terms
from ai.training.initials.expand.context import INITIALS
from ai.training.initials.expand.continuation import Inherited, Support, best
from ai.training.initials.expand.internal.collect import LEDGER, raw
from ai.training.initials.expand.internal.source import LIST, partition
from ai.training.initials.expand.write import Answer, tag

if TYPE_CHECKING:
    from ai.training.initials.expand.context import Example, Prompt
    from ai.training.initials.expand.continuation import Totals

type Results = dict[tuple[str, str, str], Counter[str]]


class Columns(NamedTuple):
    """Compare the first and subsequent uses of one spelling."""

    origins: Origins
    roles: Inherited


def restrict(origins: Origins, q: Prompt, name: str, token: str, votes: Totals) -> str:
    """Read the passage again using only names permitted by the extra position."""
    if votes[name][token]:
        return name
    allowed = 0
    for word, mask in origins.represented.items():
        if votes[word][token] >= 2:
            allowed |= mask
    if not allowed:
        return name
    pages, _ = strongest(allowed, (origins.words[w] for w in terms(q)))
    tied, _ = strongest(pages, (origins.signed[position] for position in local(q)))
    return origins.pick(tied)


def stable(
    columns: Columns, q: Prompt, name: str, chosen: str, forward: Support
) -> str:
    """Verify both unchanged follower and stability on a second pass."""
    origins, votes = columns.origins, columns.roles.by_name
    if forward.check(votes[name]) != chosen:
        raise ValueError("Cannot reproduce the saved follower")
    revised = restrict(origins, q, name, chosen, votes)
    again = forward.check(votes[revised])
    if again != chosen or restrict(origins, q, revised, again, votes) != revised:
        raise ValueError("Loop has not stabilized")
    return revised


def compare(
    totals: Results,
    row: Example,
    g: Answer,
    columns: Columns,
    forward: Support,
) -> None:
    """Compare the saved proposals with a separate, revealed-neighbor check."""
    origins, roles = columns
    q = row.prompt
    first = g.choices["align"]
    if tag(q) != g.tag or origins.read(q).choices["align"] != first:
        raise ValueError("Cannot reproduce the saved reading")
    chosen = g.followers["chosen"]
    closed = stable(columns, q, first, chosen, forward)
    panels = ["all"]
    if row.answer.isalpha() and row.answer not in origins.components:
        panels.append("other")
    for key, token in (
        ("plain", forward.plain),
        ("chosen", chosen),
        ("observed", row.answer),
    ):
        for label, votes in (
            ("after", roles.by_name),
            ("before", roles.before),
            ("rotate", roles.rotated),
        ):
            new = (
                closed
                if key == "chosen" and label == "after"
                else restrict(origins, q, first, token, votes)
            )
            for panel in panels:
                count = totals[(panel, key, label)]
                count["n"] += 1
                count["old"] += first == row.spelling.casefold()
                count["new"] += new == row.spelling.casefold()
                if new != first:
                    count["switch"] += 1
                    count["gain"] += new == row.spelling.casefold()
                    count["loss"] += first == row.spelling.casefold()


def report() -> None:
    """Run on all internally held-out ordinary first uses with a later link."""
    totals: Results = defaultdict(Counter)
    mask = LIST.read_bytes()
    with LEDGER.open(encoding="utf-8") as saved:
        for j in INITIALS:
            training, held = partition(mask, j)
            qs = {x: [r.prompt for r in rows] for x, rows in held.items()}
            original = raw(j, mask, training, qs)
            for x in sorted(held):
                roles = Inherited(training.later[x], training.earlier[x])
                origins = Origins(training.earlier[x], qs[x])
                for row in held[x]:
                    g = Answer(*json.loads(next(saved)))
                    votes = original[x].votes(row.prompt).ordinary
                    forward = Support(votes, best(votes, ""))
                    if forward.plain != g.followers["plain"]:
                        raise ValueError("Different ordinary choice")
                    compare(totals, row, g, Columns(origins, roles), forward)
            del training, held, original, qs
        if next(saved, None):
            raise ValueError("Extra predictions")
    print("panel follower evidence n initial revised changed gained lost")
    for keys, score in sorted(totals.items()):
        print(*keys, *(score[k] for k in ("n", "old", "new", "switch", "gain", "loss")))


if __name__ == "__main__":
    report()
