"""Inspect a single evaluated article locally with attribution and the displayed evidence."""

from __future__ import annotations

import argparse
import json
from typing import TYPE_CHECKING

from ai.training.simple.reading import (
    competition,
    complete,
    construct,
    decisions,
    number,
    packets,
    panels,
    relation,
    unshared,
    votes,
)
from ai.training.simple.reading.corpus import (
    COHORTS,
    SPLITS,
    Corpus,
    Key,
    display,
    path,
)

if TYPE_CHECKING:
    from pathlib import Path


def source(who: Key) -> None:
    """Show the two contributor communities for an original November 2023 pair."""
    with path(who.part, who.cohort, "meta").open(encoding="utf-8") as f:
        row = next(line for i, line in enumerate(f) if i == who.row)
    print(
        "Wikipedia contributors",
        who.code(),
        *row.rstrip("\n").split("\t")[-2:],
        sep="\t",
    )


def judgment(panel: votes.Panel, who: Key, *, show: bool) -> None:
    """Join coded ratings to visible material without printing any agent identifier."""
    rubric = packets.VIEWS[panel.view]
    found = False
    for case in panel.judgments:
        if show and case.trial.who != who:
            continue
        found = True
        for method, answers in case.by_method.items():
            fields = case.trial.alternatives[method]
            codes = ["".join(a) for a in answers] if answers is not None else ["-", "-"]
            print(
                case.trial.who.code(),
                case.trial.group,
                panel.view,
                method,
                *codes,
                sep="\t",
            )
            if show and fields is not None:
                print(
                    json.dumps(
                        dict(zip(rubric.columns, fields, strict=True)),
                        ensure_ascii=False,
                    )
                )
    if not found:
        raise ValueError("Article was not in this reading panel")


def reading(who: Key, study: str, *, show: bool) -> None:
    """Verify each assignment before printing a view of the local packet."""
    if who.part in {"dev", "calibrate"}:
        raise ValueError("No ratings were obtained on these articles")
    if not panels.offered(who.part, study):
        raise ValueError("No such panel")
    if show:
        source(who)
        if study == "relation":
            items = [q for q in relation.sample(who.part) if q.who == who]
            if items:
                for method, candidate in items[0].proposals.items():
                    if candidate != who:
                        print(method, end="\t")
                        source(candidate)
    for name, examples in panels.build(who.part, study).items():
        judgment(votes.Panel.load(who.part, name, examples), who, show=show)


def table(ledger: Path, who: Key) -> None:
    """Find an article in a published placement experiment."""
    print(ledger)
    with ledger.open(encoding="ascii") as f:
        print(next(f), end="")
        for line in f:
            if line.startswith(f"{who.row}\t"):
                print(line, end="")


def exchange(who: Key) -> number.Exchange:
    """Require eligibility for the two-value comparison."""
    if who.cohort != "same":
        raise ValueError(
            "The role and Collection studies require an equal-title article"
        )
    for item in number.cohort(who.part):
        if item.who == who:
            return item
    raise ValueError("No eligible number pair on this article")


def positions(who: Key) -> None:
    """Reveal the two ordinary roles and the signed cells with any masked task."""
    case = exchange(who)
    source(who)
    print("Ordinary", display(case.source), sep="\t")
    print("Simple", display(case.simple), sep="\t")
    print("Site", case.site, case.x, case.y, case.strength, sep="\t")
    table(decisions.OUT / f"{who.part}.tsv", who)


def masked(who: Key) -> None:
    """Preserve the actual offsets before and after withholding shared spellings."""
    if who.cohort != "same":
        raise ValueError("The disjoint study uses the equal-title cohort")
    for page in unshared.pages(who.part):
        if page.who == who:
            source(who)
            with Corpus(who.part) as corpus:
                for edition in ("en", "simple"):
                    print(edition, display(corpus.read(who, edition)), sep="\t")
            print("Before", page, sep="\t")
            print("After", unshared.project(page), sep="\t")
            table(unshared.OUT / f"{who.part}.tsv", who)
            return
    raise ValueError("No eligible pair of unique origins on this article")


def construction(who: Key) -> None:
    """Run all three constraints on the original request before showing the target."""
    page = exchange(who)
    if page.site.pivot < 3:
        raise ValueError("Insufficient preceding positions")
    visible = page.simple[: page.site.pivot - 3]
    q = construct.Question.ask(who.row, page.source, visible)
    table_ = complete.learned(construct.evidence(), construct.PRINCIPAL)
    proposals = competition.offers(q, table_)
    source(who)
    print("Ordinary", display(page.source), sep="\t")
    print("Opening", display(visible), sep="\t")
    print("rule", "result", "ordinary_position", "support", "moved", "words", sep="\t")
    for label, result in (
        ("original", proposals.original),
        ("changed", proposals.changed),
        ("moving", proposals.moving),
    ):
        state, i, score, moved, text = result.result()
        target = page.source[i] if i >= 0 else ""
        print(label, state, i, score, moved, (text + " " + target).strip(), sep="\t")
        for pattern in complete.traces(table_, q, result, movement=label == "moving"):
            print("Placement", *map(repr, pattern), sep="\t")
    print("Intended position", page.site.original, sep="\t")
    print("Simple", display(page.simple), sep="\t")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("part", choices=SPLITS)
    cli.add_argument(
        "study", choices=(*panels.PANELS, "positions", "masked", "collections")
    )
    cli.add_argument(
        "row", type=int, nargs="?", help="zero-based row, omit to list panel votes"
    )
    cli.add_argument("--cohort", choices=COHORTS, default="same")
    args = cli.parse_args()
    if args.study not in panels.PANELS and args.row is None:
        cli.error("A non-panel study needs a row number")
    key = Key(args.part, args.cohort, args.row if args.row is not None else -1)
    if args.study in panels.PANELS:
        reading(key, args.study, show=args.row is not None)
    elif args.study == "positions":
        positions(key)
    elif args.study == "masked":
        masked(key)
    else:
        construction(key)
