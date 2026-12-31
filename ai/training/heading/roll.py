"""Feed whole generated short lines back for four places from the article lead."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import groupby
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.heading.feedback import rare
from ai.training.heading.lines import Positions
from ai.training.heading.origin import form
from ai.training.heading.prepare import learn, rules
from ai.training.heading.score import records
from ai.training.heading.validation import WORK
from ai.training.heading.writer import LEAD, LINE, START, Opening, Writer

if TYPE_CHECKING:
    from ai.training.boundaries.run import Boundary
    from ai.training.heading.writer import Words


def generate(
    w: Writer,
    lead: Words,
    marker: Boundary | None,
    *,
    steps: int = 4,
    show: bool = False,
) -> Words:
    """Choose whole lines, asking for continuations at every turn."""
    cues = w.origins(lead)
    code = START
    span = rules(marker, lead)["edge"] if marker else None
    result = []
    for depth in range(steps):
        origin = w.direct(Opening(lead, cues, code, depth))
        answer = origin.choose(LINE).code
        token = w.heads[answer]
        if span:
            line = Positions(lead, span.span, ()).read(token)
            code = w.codes.get(form(line, lead, span), 0)
        else:
            line = token
            code = answer
        if show:
            vote = origin.choose(LINE)
            print(
                depth + 1,
                line,
                token,
                w.cues[vote.cue],
                vote,
                "End decision",
                origin.stop(),
            )
        if not line:
            break
        result.append(line)
    return tuple(result)


def report(split: str, marker: Boundary) -> None:
    """Require every preceding generated line to match, including the first."""
    w = Writer()
    other = Writer(WORK / "origin1")
    names = rare(w, split)
    counts: Counter[str] = Counter()
    for key, cases in groupby(records(w, split), key=lambda r: r[0].page):
        rows = list(cases)
        lead = rows[0][0].prompt.lead
        guesses = generate(w, lead, None), generate(other, lead, marker)
        truth = tuple(t.outcome.line for t, _ in rows[:-1])
        for n in range(1, min(4, len(truth)) + 1):
            counts[f"n{n}"] += 1
            counts[f"literal{n}"] += guesses[0][:n] == truth[:n]
            if guesses[1][:n] == truth[:n]:
                counts[f"moved{n}"] += 1
                if any(x not in w.codes and x not in names for x in truth[:n]):
                    counts[f"new{n}"] += 1
                    print("Unseen in exact prefix", key, n, guesses[1][:n])
    print(dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--page")
    parser.add_argument("--steps", type=int, default=5)
    args = parser.parse_args()
    boundary = learn()
    if args.page:
        articles = Articles(args.split)
        first = articles.paragraphs(articles.by_id(args.page))[0]
        generate(
            Writer(WORK / "origin1"),
            tuple(first.split()[:LEAD]),
            boundary,
            steps=args.steps,
            show=True,
        )
    else:
        report(args.split, boundary)
