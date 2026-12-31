"""Show which observed assignments and removals changed an illustrative answer."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.revisions.locations import explain, replay
from ai.training.revisions.locations.write import SCOPE, base

if TYPE_CHECKING:
    from ai.training.revisions.locations.write import Task


def lookup(split: str, scope: str, row: int) -> Task:
    """Find the emitted masked request by its global earlier row."""
    with (base(split, scope) / "requests").open(encoding="ascii") as source:
        for line in source:
            if int(line.split(" ", 1)[0]) == row:
                return replay.request(line)
    raise KeyError(row)


def run(split: str, scope: str, row: int, at: int) -> None:
    """Reveal local source words only after reading the independent decisions."""
    item = lookup(split, scope, row)
    if at not in item.queries or item.new < 0:
        raise ValueError("Expected an issued request on an assigned paragraph")
    earlier = Articles(split)
    old = earlier.by_row(row)
    x = earlier.paragraphs(old)[row - old.first].split()
    with Paragraphs(split) as later:
        page = later.by_row(item.new)
        y = later.text(item.new).split()
    targets = {j for j, value in enumerate(y) if value == x[at]}
    print(page.title, page.page, page.revision_url)
    print("rows", row, item.new, "lengths", len(x), len(y))
    print("query", x[at], at, "targets", *sorted(targets))
    previous: replay.Matches = {}
    history = replay.stages(item, "last")
    for r, state in enumerate(history):
        print("round", r, "answer", explain.bounded(item, state, at))
        print("nearest earlier coordinates", replay.nearest(sorted(state), at))
        for a, b in sorted(state.items() - previous.items()):
            if x[a] != y[b] or not item.x[a] or item.y[b] != item.x[a]:
                raise ValueError("An origin is hidden or has a different spelling")
            if abs(a - at) <= 10:
                print("new origin", a, b, x[a])
        previous = state
    one = explain.bounded(item, history[min(1, len(history) - 1)], at)
    final = explain.bounded(item, history[-1], at)
    if (one in targets) != (final in targets):
        effect = explain.evaluate(item, at, one, final, targets)
        print("individual first-round reversals", *effect.flips)
        print("final nearest removal", effect.nearest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("row", type=int)
    parser.add_argument("at", type=int)
    parser.add_argument("--scope", choices=SCOPE, default="full")
    args = parser.parse_args()
    run(args.split, args.scope, args.row, args.at)
