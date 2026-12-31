"""Trace the first gain and loss from reopening a partially agreed continuation."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.opening.interior.live.check import Audit
from ai.training.prose.opening.interior.live.reader import Interior
from ai.training.prose.opening.interior.live.rollout.audit import compare
from ai.training.prose.opening.interior.live.rollout.exit.write import (
    MAIN,
    Experiment,
    draft,
)
from ai.training.prose.opening.interior.live.rollout.report import cases
from ai.training.prose.opening.interior.live.rollout.step import generate
from ai.training.prose.opening.interior.live.view import trained
from ai.training.prose.opening.show import credit

if TYPE_CHECKING:
    from ai.training.prose.live.write import Draft
    from ai.training.prose.opening.interior.live.rollout.follow import Route
    from ai.training.prose.opening.interior.resolve.run import Entry


def select(route: Route, which: str) -> str:
    """Look for a changed exact outcome on the common six-position task."""
    old = route.follow("pair", "6").hits >= 6
    if which == "exit":
        n = Experiment(route, "pair").scores()[MAIN].hits
    else:
        n = route.follow("pair", which).hits
    if old == (n >= 6):
        return ""
    return "loss" if old else "gain"


def display(reader: Interior, name: str, result: Draft) -> None:
    """Show each training source needed to write the first six positions."""
    print(name, "first six", reader.names.show(result.words[:6]), "stop", result.stop)
    written = 0
    for step in result.steps:
        if written >= 6:
            break
        info = reader.trace(step)
        print(info["cut"], info["via"], info["taken"], "W", step.evidence.one.width)
        print("  donor", info.get("source", ""), info.get("donor", ""))
        if "outside_source" in info:
            print("  outside", info["outside_source"], info["outside_offer"])
        written += len(step.taken)


def compare_drafts(audit: Audit, q: Entry, route: Route, which: str) -> None:
    """Write the original and changed branch before exposing the later words."""
    reader = audit.reader
    visible = audit.remap(tuple(audit.data.row(q.row, q.cut)))
    old = generate(reader, visible, "pair", "6", 24)
    other = (
        draft(reader, visible, "pair", MAIN)
        if which == "exit"
        else generate(reader, visible, "pair", which, 24)
    )
    print("request", q.number, "k", route.at(0).options["pair"].k)
    print("opening", reader.names.show(visible))
    display(reader, "six", old)
    display(reader, which, other)
    reference = audit.remap(route.expected[:6])
    print("reference", reader.names.show(reference))
    print("author widths", tuple(audit.one[q.number * 8 : (q.number + 7) * 8 : 8]))
    compare(audit, route, "pair_6", old)
    if which != "exit":
        compare(audit, route, "pair_" + which, other)
    if (other.words[:6] == reference) != (select(route, which) == "gain"):
        raise ValueError("Wrong live continuation")
    reader.other.clear()


def inspect(split: str, which: str) -> None:
    """Take the first partial agreement in each direction, in opening order."""
    print(
        "Adapted from English Wikipedia, CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/"
    )
    desired = {"gain", "loss"}
    with Paragraphs(split) as source, Interior(trained(), trace=True) as reader:
        audit = Audit(reader, split)
        for s, r, route in cases(split):
            if r.n < 6 or not 0 < route.at(0).options["pair"].k < 6:
                continue
            outcome = select(route, which)
            if outcome in desired:
                print(outcome, credit(source.by_row(s.entry.row)))
                compare_drafts(audit, s.entry, route, which)
                desired.remove(outcome)
                if not desired:
                    break


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--mode", choices=("block", "shared", "exit"), default="shared")
    args = parser.parse_args()
    inspect(args.split, args.mode)
