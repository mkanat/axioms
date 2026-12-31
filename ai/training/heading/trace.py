"""Trace the columns used for a few real articles and an invented lead."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.encyclopedia import tokenize
from ai.training.heading.edges import apply
from ai.training.heading.mirror import LEAD, Table, combined, following, sources
from ai.training.heading.openings import trials
from ai.training.heading.prepare import learn, rules
from ai.training.heading.validation import WORK
from ai.training.heading.writer import (
    DIRECT,
    LATER,
    LINE,
    START,
    Writer,
    best,
)

if TYPE_CHECKING:
    from ai.training.boundaries.run import Boundary
    from ai.training.heading.openings import Trial
    from ai.training.heading.writer import Opening

EXAMPLES = (
    ("dev", "4118832", 2),
    ("test", "19429779", 6),
    ("test", "4243396", 0),
    ("test", "5947497", 2),
)


def opening(w: Writer, split: str, page: str, cut: int) -> Trial:
    """Locate the observation by page ID and last visible paragraph."""
    a = Articles(split)
    rows = a.paragraphs(a.by_id(page))
    return next(t for t in trials(w, page, rows, bytes(len(rows))) if t.cut == cut)


def changed(w: Writer, q: Opening, marker: Boundary) -> None:
    """Show the movement as well as the final words."""
    edge = rules(marker, q.lead)["edge"]
    response = w.complete(q)
    form = w.body[3][response.trigger.code]
    print(
        "Interval",
        edge.span,
        edge.span.text(q.lead),
        "by",
        w.cues[response.trigger.cue],
        response.trigger,
        "positions",
        form,
        "yielding",
        apply(form, q.lead, edge),
    )


def read_back(t: Table, w: Writer, example: Trial) -> None:
    """Trace the competition between the old and additional matching columns."""
    q = example.prompt
    rows = sources(t, q, w.origins(example.outcome.after))["paired"]
    winner = combined(rows, w.direct(q).choose(LINE), after=False)
    direct = combined(rows, w.align(DIRECT, LATER, q.cues).choose(LINE), after=True)
    print(
        "Reading",
        w.heads[winner],
        "then",
        w.heads[following(w, q, winner)],
        "direct",
        w.heads[direct],
    )
    counts = [r for r in rows if r.total >= 16 and r.here]
    if counts:
        top = max(
            counts, key=lambda r: (r.here_count / r.total, r.total, -r.cue, -r.origin)
        )
        at = top.origin
        if at >= LEAD:
            second = w.cues[at - LEAD]
        elif at in {START, LATER}:
            second = "Start" if at == START else "later"
        else:
            second = w.heads[at]
        print(
            "Strongest additional",
            w.cues[top.cue],
            "with",
            second,
            "gives",
            w.heads[top.here],
            top.here_count,
            "of",
            top.total,
        )


def show(examples: list[tuple[str, str, int]]) -> None:
    """Show the fixed writing inputs and distinguish the subsequent reading task."""
    marker = learn()
    w = Writer()
    edge = Writer(WORK / "edge")
    mirror = Table()
    for split, page, cut in examples:
        item = opening(w, split, page, cut)
        q = item.prompt
        prior = best(w.direct(q).base, LINE)
        lead = w.align(DIRECT, LATER if q.depth else START, q.cues).choose(LINE)
        print(split, page, cut, " ".join(q.lead))
        print("Prior", w.heads[prior.code], prior, "lead", w.heads[lead.code], lead)
        w.explain(q)
        changed(edge, q, marker)
        print("Observed", item.outcome.line, " ".join(item.outcome.after))
        if item.outcome.line:
            read_back(mirror, w, item)
            answer = opening(w, split, page, cut + item.outcome.gap + 1)
            print("Next line", answer.outcome.line)
    lead = tokenize("Aule Veth was an American actor, composer and writer.")
    print("Invented", lead)
    q = w.context(lead, [])
    w.explain(q)
    changed(edge, q, marker)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--article", nargs=3, metavar=("SPLIT", "ID", "CUT"))
    args = parser.parse_args()
    if args.article:
        part, key, position = args.article
        show([(part, key, int(position))])
    else:
        show(list(EXAMPLES))
