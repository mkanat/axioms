"""Inspect a single occurrence and the training evidence before and after."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.opening.interior.sensitivity.audit import (
    Replay,
    choose,
    replaced,
    score,
)
from ai.training.prose.opening.interior.sensitivity.ledger import cases
from ai.training.prose.opening.interior.sensitivity.run import paths
from ai.training.prose.opening.show import credit, frame, six

if TYPE_CHECKING:
    from ai.training.prose.opening.interior.sensitivity.ledger import Case
    from ai.training.prose.opening.ledger import Tokens


def align(x: Tokens, y: Tokens, start: int) -> list[tuple[int, Tokens]]:
    """Describe every strongest displacement using absolute prompt positions."""
    hits: dict[int, list[int]] = defaultdict(list)
    for i, s in enumerate(x):
        for j, t in enumerate(y):
            if s == t:
                hits[j - i].append(start + i)
    best = max(map(len, hits.values()), default=0)
    return [(k, tuple(v)) for k, v in hits.items() if len(v) == best]


def explain(
    r: Replay, c: Case, i: int, target: Paragraphs, examples: Paragraphs
) -> None:
    """Show the two decisive contributors. Reply labels can have more supporters."""
    b, t = c.ballot, c.track
    visible = tuple(r.target.row(b.row, b.cut))
    start = b.width + b.a
    x = visible[start : -b.z]
    changed = replaced(x, i - start)
    words = target.text(b.row).split()
    donors = r.prepare(c, visible)
    prior = {d.site: score(x, d.inside) for d in donors}
    after = {d.site: score(changed, d.inside) for d in donors}
    left, right = choose(donors, prior), choose(donors, after)
    flags, labels = t.edit(i)
    if left.choices != t.original or right.choices != labels:
        raise ValueError("Replayed choices disagree")
    print("Request", b.number, credit(target.by_row(b.row)))
    print(frame(words, b.cut, b.width, b.a, b.z))
    print(
        "Replace occurrence",
        i,
        words[i],
        "flags",
        flags,
        "co-leaders",
        t.leaders,
        "votes each",
        b.top,
    )

    def emit(title: str, ix: int) -> None:
        site = r.matrix.site(ix)
        y = next(d.inside for d in donors if d.site == ix)
        print(title, ix, credit(examples.by_row(site.row)))
        row = examples.text(site.row).split()
        print(frame(row, site.cut, site.width, b.a, b.z))
        print("Original", prior[ix], align(x, y, start))
        print("Edited", after[ix], align(changed, y, start))
        reply = row[site.cut :]
        if site.step < 6:
            reply = (
                reply[: site.step] + words[: b.width] + reply[site.step + site.width :]
            )
        print("Transferred", six(reply))

    emit("Original", left.origins[0])
    emit("Edited", right.origins[0])
    print("Reference", six(words[b.cut :]))


def show(split: str, ids: dict[int, int]) -> None:
    """Inspect prechosen request numbers after scoring."""
    p = paths("full")
    r = Replay(p, split)
    print(
        "Adapted from English Wikipedia, CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/"
    )
    with Paragraphs(split) as target, Paragraphs("train") as examples:
        for c in cases(p, split):
            i = ids.pop(c.track.number, None)
            if i is not None:
                explain(r, c, i, target, examples)
            if not ids:
                return
    raise ValueError(("No qualifying opening", sorted(ids)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("pairs", nargs="+", metavar="REQUEST:POSITION")
    args = parser.parse_args()
    show(args.split, {int(a): int(b) for a, b in (v.split(":") for v in args.pairs)})
