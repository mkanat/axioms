"""Try one complete old paragraph without supplying a desired change or position."""

from __future__ import annotations

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.revisions.movement.data import COHORTS, build
from ai.training.revisions.movement.run import Experiment
from ai.training.revisions.movement.write import METHODS, Writer, locations

if TYPE_CHECKING:
    from ai.training.revisions.movement.data import Words
    from ai.training.revisions.movement.write import Choice


def match(trial: Experiment, prompt: str) -> list[int]:
    """Give the same old-only matcher one new row."""
    exe = build(trial.directory, "align")
    with TemporaryDirectory(dir=trial.directory) as tmp:
        source = Path(tmp) / "old"
        result = Path(tmp) / "matches"
        source.write_text(prompt + "\n", encoding="utf-8")
        locations(
            exe, trial.movements.with_suffix(".rules"), source, result, training=False
        )
        return list(map(int, result.read_text(encoding="ascii").split()))[1:]


def describe(writer: Writer, c: Choice, source: Words) -> None:
    """Show old and new signed positions and the pages supporting each decision."""
    r = writer.prior.rules[c.rule]
    p = r.frame.placement(source, c.at)
    old_x = -len(p.x) - len(p.m)
    new_x = len(p.y) + len(p.n)
    print("X", *p.x, " | Y", *p.y)
    print("X start relative to Y start", old_x, "=>", new_x)
    print(
        "Training rule",
        c.rule,
        "at",
        c.at,
        "page",
        r.first_page,
        "old row",
        r.first_row,
        "start",
        r.first_pos,
    )
    print("Required Masses", *r.frame.pattern)
    print("Movement pages", r.pages, "of", writer.prior.pages[c.rule])
    print(
        "Complete rule pages",
        writer.prior.complete[c.rule],
        "unchanged pages",
        writer.prior.unchanged[c.rule],
    )
    print("Moving partners", writer.roles.status(p))
    print("Proposed", *source[: c.at], *p.new, *source[c.at + len(p.old) :])


def main() -> None:
    """Print alternatives without affecting any validation or scoring ledger."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text")
    parser.add_argument("--cohort", choices=COHORTS, default="leads")
    parser.add_argument("--method", choices=(*METHODS, "majority"), action="append")
    args = parser.parse_args()
    trial = Experiment(args.cohort)
    plain = tokenize(args.text)
    source = tuple(plain.split())
    calls = match(trial, plain)
    writer = Writer(trial.movements)
    options = dict(zip(METHODS, writer.choose(source, calls), strict=True))
    c = options["all"]
    options["majority"] = c if c and writer.prior.rank[c.rule][0] * 2 > 1 else None
    print("Supplied", plain)
    for name in args.method or ["majority", "whole", "all"]:
        print(name)
        if answer := options[name]:
            describe(writer, answer, source)
        else:
            print("Keep the supplied paragraph")


if __name__ == "__main__":
    main()
