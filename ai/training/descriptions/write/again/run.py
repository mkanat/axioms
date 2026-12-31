"""Check further transfers on the same paragraphs as the direct exchange study."""

from __future__ import annotations

import argparse
from collections import defaultdict
from contextlib import ExitStack
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.write.channel import Trial, issue
from ai.training.descriptions.write.encode import root
from ai.training.descriptions.write.run import CHECKS, digest
from ai.training.descriptions.write.score import (
    Answer,
    Figures,
    articles,
    trial,
    verify,
    write,
)

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path
    from typing import TextIO

    from ai.training.descriptions.write.score import Panel


class Events(NamedTuple):
    """Record how many sources in an unchanged witness set used new positions."""

    n: int
    active: int
    changed: int
    multiple: int
    extra: int
    prior_depth: int
    chosen_depth: int
    alternative_depth: int
    switch: int


def groups(e: Events, results: dict[str, Answer]) -> Iterable[str]:
    """Flag overlapping subsets of pages, before using any of the gold answers."""
    yield "all"
    if e.active:
        yield "attempted"
    if e.changed:
        yield "vote_changed"
    if e.multiple:
        yield "third_or_later"
    if e.extra:
        yield "unmentioned"
    if e.switch:
        yield "winner_changed"
    if e.chosen_depth:
        yield "new_witness"
    if results["repeat"] != results["initial"]:
        yield "effective"
    if results["helper"] != results["repeat"]:
        yield "effective_helper"


def include(
    panel: Panel, page: int, actual: Answer, rows: dict[str, Answer], e: Events
) -> None:
    """Compare direct, elected and earliest actual effects separately."""
    for group in groups(e, rows):
        for name, value in rows.items():
            if name.startswith(("early_", "helper_")):
                continue
            panel[(group, name)].add(page, actual, value, rows["initial"])
    panel[("paired", "against_weak")].add(page, actual, rows["repeat"], rows["weak"])
    panel[("paired", "same_source")].add(page, actual, rows["repeat"], rows["origin"])
    panel[("paired", "helper")].add(page, actual, rows["helper"], rows["repeat"])
    panel[("paired", "helper_source")].add(
        page, actual, rows["helper"], rows["helper_origin"]
    )
    if e.changed:
        panel[("first_change", "repeat")].add(
            page, actual, rows["early_new"], rows["early_old"]
        )
    if e.extra:
        panel[("first_change", "helper")].add(
            page, actual, rows["helper_new"], rows["helper_old"]
        )


def score(base: Path, split: str, *, pilot: bool = False) -> Panel:
    """Verify original controls and all ledger identities before comparing."""
    outputs = base / "again"
    seal = outputs / f"{split}.blank.sha256"
    verify(seal)
    for a, b in (("repeated", "initial"), ("less", "weak")):
        if digest(base / f"{split}.{a}.blank.tsv") != digest(
            outputs / f"{split}.{b}.blank.tsv"
        ):
            raise ValueError(f"Direct comparison differs for {a}")
    table: Panel = defaultdict(Figures)
    with ExitStack() as stack:
        fields = stack.enter_context(
            (outputs / f"{split}.blank.events.tsv").open(encoding="utf-8")
        )
        files: dict[str, TextIO] = {}
        for line in seal.read_text(encoding="utf-8").splitlines():
            path = outputs / line.split("/")[-1]
            if path.name.endswith(".blank.tsv"):
                method = path.name.split(".")[1]
                files[method] = stack.enter_context(path.open(encoding="utf-8"))
        for page, (p, d) in enumerate(articles(split, pilot=pilot)):
            i, k, *details = map(int, next(fields).split())
            if (i, k) != (page, 0):
                raise ValueError("Unpaired pages")
            e = Events(*details)
            rows = trial(files, page, 0)
            if p and d:
                include(table, page, Answer("end", d), rows, e)
        if fields.readline() or any(f.readline() for f in files.values()):
            raise ValueError("Extra answers")
    write(outputs / f"{split}.effects.tsv", table)
    return table


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("issue", "score"))
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use dev for the rehearsal")
    folder = root(pilot=args.pilot)
    if args.action == "issue":
        source = CHECKS / "pilot" if args.pilot else CHECKS
        issue(
            folder,
            source / f"{args.split}.blank.tsv",
            folder / "again",
            Trial(args.split),
            area="again",
        )
    else:
        for (label, rule), v in sorted(
            score(folder, args.split, pilot=args.pilot).items()
        ):
            if label in {"all", "first_change", "paired"}:
                print(label, rule, v.n, v.exact, v.changes, v.gains, v.losses)
