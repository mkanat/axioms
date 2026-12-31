"""Inspect the first favorable and unfavorable reference-to-placement contrasts."""

from __future__ import annotations

import argparse
from contextlib import ExitStack
from typing import TYPE_CHECKING

from ai.training.prose.opening.interior.audit import ballots
from ai.training.prose.opening.interior.meaning.examples import Show, snippet
from ai.training.prose.opening.interior.meaning.placement.outcomes import outcomes
from ai.training.prose.opening.interior.resolve.run import pad
from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.ledger import Text
from ai.training.prose.opening.show import credit, six

if TYPE_CHECKING:
    from ai.training.prose.opening.interior.audit import Ballot
    from ai.training.prose.opening.interior.meaning.placement.outcomes import Event


def contrast(show: Show, target: Text, b: Ballot, e: Event) -> None:
    """Show both article representatives and the actual proposed return of X, if any."""
    q = e.q
    article = show.articles.text(q.row).split()
    print(q.number, q.position, credit(show.articles.by_row(q.row)))
    print(snippet(article, q.position, q.width), show.title(q.key))
    print("opening ends", " ".join(article[max(0, b.cut - 9) : b.cut]))
    print("reference", six(article[b.cut :]))
    x = tuple(target.row(q.row, b.width))
    for label, choices in zip(("matching", "different"), e.pair(), strict=True):
        c = choices[0]
        site = show.records.site(c.v.site)
        row = show.sources.text(site.row).split()
        start = c.v.at - show.data.starts[site.row]
        print(label, credit(show.sources.by_row(site.row)))
        print(snippet(row, start, c.v.width), show.title(c.v.key))
        h = site.step
        y = row[site.cut :]
        proposal = y[:h] + article[: b.width] + y[h + site.width :] if h < 6 else y
        if pad(site.answer(show.data, x, b.width)) != c.words:
            raise ValueError("Different proposed words")
        print("proposed", six(proposal), "M", c.v.mass, "centered", c.v.aligned)


def examples(split: str, relation: str) -> None:
    """Keep the same primary controls, reporting an absent direction explicitly."""
    desired = {"gain", "loss"}
    root, _, base = directories("full")
    target = Text(root / "prose" / split)
    stream = ballots(base / f"{split}.ballots")
    opening = next(stream)
    print(
        "Adapted from English Wikipedia, CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/"
    )
    with ExitStack() as stack:
        show = Show(stack, split)
        for key, e in outcomes(split):
            if key != relation:
                continue
            yes, no = e.pair()
            if not (yes and no):
                continue
            a, b = (side[0].words[0] == e.answer[0] for side in (yes, no))
            kind = "gain" if a else "loss"
            if a == b or kind not in desired:
                continue
            while opening.number < e.q.number:
                opening = next(stream)
            if opening.number != e.q.number:
                raise ValueError("Missing opening")
            print(kind)
            contrast(show, target, opening, e)
            desired.remove(kind)
            if not desired:
                break
    for name in sorted(desired):
        print("no", name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument(
        "--relation",
        choices=("single", "display", "start", "different"),
        default="single",
    )
    parser.add_argument("--leaders", action="store_true")
    args = parser.parse_args()
    examples(args.split, args.relation + ("_leaders" if args.leaders else "_main"))
