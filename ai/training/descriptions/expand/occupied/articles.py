"""Test whether actual opening descriptions occupy part of the proposed connector."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from contextlib import ExitStack
from typing import TYPE_CHECKING

from ai.training.descriptions.expand import cards, inputs, judge
from ai.training.descriptions.expand.occupied import learn

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

ALL = ("both", "same", "family", "occupied")


def apply(
    entries: Iterable[inputs.Request], folder: Path
) -> Iterator[tuple[inputs.Request, dict[str, cards.Answer]]]:
    """Align each visible short row with the previously elected connector."""
    lookup = {key: learn.Occupants(t) for key, t in learn.read().items()}
    src = cards.answers(folder / "width_modal" / "both.tsv")
    for q, a in zip(entries, src, strict=True):
        n = len(q.opening)
        d = q.description
        c = a.tokens[: -len(d) - 1]
        r = a.tokens[-1]
        if (a.page, a.cut, a.status, a.tokens) != (q.key, n, "end", (*c, *d, r)):
            raise ValueError("Unexpected proposed statement")
        choices = lookup[(n, r)].propose(c, d)
        yield (
            q,
            {name: a._replace(tokens=(*left, *d, r)) for name, left in choices.items()},
        )


def write(part: str) -> None:
    """Record every revised answer before looking beyond the opening."""
    place = learn.ROOT / part
    place.mkdir(exist_ok=True)
    if part == "invented":
        folder = inputs.WORK / part
        rows = inputs.invented()
    else:
        folder = inputs.WORK / part / "2"
        rows = inputs.articles(inputs.BASE, part, 2)
    changes: Counter[tuple[str, str]] = Counter()
    with ExitStack() as stack:
        outputs = {
            name: stack.enter_context(
                (place / (name + ".tsv")).open("w", encoding="utf-8")
            )
            for name in ALL
        }
        for q, answers in apply(rows, folder):
            for name, answer in answers.items():
                outputs[name].write(answer.render())
                if answer != answers["both"]:
                    changes[(q.key[0] if part == "invented" else "all", name)] += 1
    print(part, len(rows), "questions", changes, flush=True)


def compare(part: str) -> None:
    """Compare exact author positions and segments for the revised openings."""
    folder = learn.ROOT / part
    replies = {m: cards.answers(folder / (m + ".tsv")) for m in ALL}
    sizes: Counter[tuple[str, str, int]] = Counter()
    totals = judge.Panels()
    for art in judge.articles(part, 2):
        answers = {m: next(r) for m, r in replies.items()}
        groups = ["all"]
        if art.name == art.body[:2]:
            groups.append("title")
        if answers["occupied"] != answers["both"]:
            groups.append("changed")
        scores = {}
        for m, answer in answers.items():
            if answer.page != str(art.number) or answer.cut != 2:
                raise ValueError("Article out of order")
            scores[m] = judge.grade(answer, art.body[2:])
            for key in groups:
                sizes[(key, m, len(answer.tokens) - len(art.d) - 1)] += 1
        for key in groups:
            for m in ALL:
                totals.compare(key, m, "both", scores)
            totals.compare(key, "occupied", "same", scores)
            totals.compare(key, "occupied", "family", scores)
    if any(next(r, None) for r in replies.values()):
        raise ValueError("Unused proposal")
    totals.save(folder / "effects.tsv")
    with (folder / "widths.tsv").open("w", encoding="utf-8", newline="") as stream:
        out = csv.writer(stream, delimiter="\t", lineterminator="\n")
        out.writerow(("group", "method", "width", "n"))
        for k, n in sorted(sizes.items()):
            out.writerow((*k, n))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("dev", "test", "invented"))
    args = parser.parse_args()
    write(args.part)
    if args.part != "invented":
        compare(args.part)
