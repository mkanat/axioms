"""Choose between keeping and reopening at the first disputed position."""

from __future__ import annotations

import argparse
import tempfile
from bisect import bisect_right
from contextlib import ExitStack
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.interior.live.reader import Ballot, Interior
from ai.training.prose.opening.interior.live.rollout.exit.write import draft
from ai.training.prose.opening.interior.live.rollout.follow import LIMIT
from ai.training.prose.opening.interior.live.rollout.step import COMPARE, generate
from ai.training.prose.opening.interior.live.rollout.width.witnesses.run import (
    Counts,
    direct,
)
from ai.training.prose.opening.interior.live.view import CACHE, custom, trained
from ai.training.prose.opening.interior.resolve.run import pad

if TYPE_CHECKING:
    from ai.training.prose.live.names import Words
    from ai.training.prose.live.write import Draft


class Visible(NamedTuple):
    """The exact branch and all sites offering the proposed extension."""

    k: int
    counts: Counts
    witness: int

    def act(self, method: str) -> str:
        """Give the command for the single disputed position."""
        if method in {"stay", "opening_col", "one_col", "fresh"}:
            return method
        return "stay" if self.counts.decisions()[method] else "opening_col"


def inspect(reader: Interior, prompt: Words, rule: str) -> Visible:
    """Read only the supplied opening and recheck supporters from the training rows."""
    evidence = reader.inspect(prompt)
    offer, k = reader.choose(evidence, rule)
    if not 0 < k < 6:
        return Visible(k, Counts(0, 0, 0, 0, 0, 0, 0, 0), 0)
    ballot = reader.offer(evidence)
    if not isinstance(ballot, Ballot):
        raise TypeError("No alignment")
    chosen = pad(offer.reply)
    old = min(
        (a for a in ballot.d if a.words[:k] == chosen[:k]), key=lambda a: a.outside
    )
    if old.words[k] == chosen[k]:
        raise ValueError("Premature end of support")
    rows = ballot.train
    exclude = {rows.pages[rows.matrix.site(j).row] for j in ballot.r.ids}
    sites = []
    witness = 0
    for i in rows.exact(evidence):
        words = pad(tuple(rows.train.text[i + 1 : i + 7]))
        if words[:k] != chosen[:k]:
            continue
        outside = rows.pages[bisect_right(rows.train.starts, i) - 1] not in exclude
        sites.append((words, outside))
        if outside and not witness and words[k] == chosen[k]:
            witness = i
    c = direct(chosen, k, old.words[k], sites)
    if not c.other_alternate or bool(witness) != bool(c.different):
        raise ValueError("Missing supporter")
    return Visible(k, c, witness)


def write(
    reader: Interior, prompt: Words, rule: str, decision: Visible, method: str
) -> Draft:
    """Resume normal writing from the actual generated positions."""
    if 0 < decision.k < 6:
        return draft(reader, prompt, rule, "at_" + decision.act(method))
    return generate(reader, prompt, rule, "block", LIMIT)


def main() -> None:
    """Show all branches and the training source of the proposed additional word."""
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--training", action="append", type=Path)
    source.add_argument("--pilot", action="store_true")
    parser.add_argument("--rule", choices=COMPARE, default="pair")
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("opening")
    args = parser.parse_args()
    with ExitStack() as stack:
        if args.training:
            CACHE.mkdir(parents=True, exist_ok=True)
            root = Path(stack.enter_context(tempfile.TemporaryDirectory(dir=CACHE)))
            custom(args.training, root)
        else:
            root = trained(pilot=args.pilot)
        reader = stack.enter_context(Interior(root, trace=args.trace))
        prompt = reader.names.encode(args.opening)
        if not prompt:
            raise ValueError("Use a nonempty opening")
        decision = inspect(reader, prompt, args.rule)
        print("k", decision.k)
        if 0 < decision.k < 6:
            c = decision.counts
            print("all", c.keep, "of", c.n, "outside", c.different, "of", c.outside)
        for method in ("opening_col", "stay", "outside"):
            generated = write(reader, prompt, args.rule, decision, method)
            print(method, reader.names.show(generated.words), generated.stop)
            if args.trace:
                for step in generated.steps:
                    print(reader.trace(step))
        if args.trace and decision.witness:
            print(
                "outside contributor to next position",
                reader.sources.locate(decision.witness),
            )


if __name__ == "__main__":
    main()
