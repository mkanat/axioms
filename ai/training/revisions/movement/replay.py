"""Recover old text, movement evidence and actual revisions for named old-row IDs."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.revisions.movement.ask import describe
from ai.training.revisions.movement.data import COHORTS, observations, pairs
from ai.training.revisions.movement.run import Experiment
from ai.training.revisions.movement.score import read_choices
from ai.training.revisions.movement.write import METHODS, Writer

if TYPE_CHECKING:
    from ai.training.revisions.movement.data import Observation
    from ai.training.revisions.movement.write import Choice

type Location = tuple[int, int, int]


def originals(
    trial: Experiment, writer: Writer, selected: set[Choice]
) -> dict[Location, Observation]:
    """Find the first movement that motivated each selected rule."""
    wants = {location(writer, c) for c in selected}
    found = {}
    source = trial.movements
    with source.open(encoding="utf-8") as f:
        for e in observations(f):
            key = e.ref.page, e.ref.old_row, e.i
            if key in wants:
                found[key] = e
                if len(found) == len(wants):
                    return found
    if len(found) != len(wants):
        raise ValueError("Missing training example")
    return found


def location(writer: Writer, c: Choice) -> Location:
    """Retrieve the original training page, row and starting token."""
    r = writer.prior.rules[c.rule]
    return r.first_page, r.first_row, r.first_pos


def replay(trial: Experiment, ids: set[int], method: str) -> None:
    """Match by old row and display the contributing page and revision coordinates."""
    writer = Writer(trial.movements)
    found = set()
    show = []
    selected = set()
    with (
        trial.ledger.open(encoding="ascii") as answers,
        trial.paired(trial.split).open(encoding="utf-8") as source,
    ):
        for i, (line, text) in enumerate(zip(answers, source, strict=True)):
            old_row = int(text.split("\t", 3)[2])
            if old_row not in ids:
                continue
            (pair,) = pairs((text,))
            c = read_choices(line, i)["all" if method == "majority" else method]
            if c and method == "majority" and 2 * writer.prior.rank[c.rule][0] <= 1:
                c = None
            if c:
                selected.add(c)
            found.add(old_row)
            show.append((pair, c))
    if ids != found:
        raise ValueError(f"Missing old rows {sorted(ids - found)}")
    examples = originals(trial, writer, selected)
    old = Articles(trial.split)
    with Paragraphs(trial.split) as current:
        for pair, c in show:
            ref = pair.ref
            previous = old.by_row(ref.old_row)
            later = current.by_row(ref.new_row)
            if (
                int(previous.page) != ref.page
                or later.page != ref.page
                or later.revision != ref.revision
            ):
                raise ValueError("Wrong page or revision")
            print("Page", ref.page, "old row", ref.old_row, previous.title)
            print("Earlier", *pair.old)
            if c:
                describe(writer, c, pair.old)
                e = examples[location(writer, c)]
                print("First witness", *e.parts.old, "=>", *e.parts.new)
                print("Training revision", e.ref.revision)
            else:
                print("Keep the supplied paragraph")
            print("Later", *pair.new)
            print(later.title, later.revision_url)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cohort", choices=COHORTS)
    p.add_argument("row", nargs="+", type=int)
    p.add_argument("--method", choices=(*METHODS, "majority"), default="all")
    p.add_argument("--split", choices=("dev", "test"), default="dev")
    a = p.parse_args()
    replay(Experiment(a.cohort, a.split), set(a.row), a.method)
