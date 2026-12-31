"""Measure complete statements and one position next to the observed short row."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING

from ai.training.descriptions.expand import cards, inputs, judge, seat

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.descriptions.expand.inputs import Words


def placement(d: Words, body: Words) -> int:
    """Find the first complete D inside prose with at least one connector position."""
    return next(
        (
            j
            for j in range(1, min(29, len(body) - len(d) + 1))
            if body[j : j + len(d)] == d
        ),
        0,
    )


def groups(
    article: judge.Article, k: int, info: dict[str, str], first: set[Words]
) -> list[str]:
    """Assign overlapping panels independently of individual writer answers."""
    d = article.d
    out = ["all"]
    exact = article.body[:2] == article.name
    if exact:
        out.append("name")
    if int(info["held"]):
        out.append("withheld")
    if k:
        out.append("placed")
        if exact:
            out.append("name_placed")
        if k + len(d) + 3 == len(article.body):
            out.append("single")
    if not int(info["known"]):
        out.append("unseen_initial")
    if not int(info["depth"]):
        out.append("no_final_anchor")
    if d not in first:
        out.append("one_per_description")
        first.add(d)
    return out


def score(part: str, folder: Path, *, pilot: bool = False) -> None:
    """Count every cut, then check the cases where the name really did fit."""
    counts = judge.Panels()
    first: set[Words] = set()
    with (folder / "support.tsv").open(encoding="ascii") as stream:
        evidence = csv.DictReader(stream, delimiter="\t")
        methods = evidence.fieldnames
        if not methods:
            raise ValueError("No proposed methods")
        columns = methods[6:]
        replies = {name: cards.answers(folder / (name + ".tsv")) for name in columns}
        for article, info in zip(
            judge.articles(part, 2, pilot=pilot), evidence, strict=True
        ):
            slate = {name: next(src) for name, src in replies.items()}
            if str(article.number) != info["page"] or any(
                r.page != info["page"] or r.cut != 2 for r in slate.values()
            ):
                raise ValueError("Misaligned statement")
            d = article.d
            for answer in slate.values():
                if answer.status != "end" or answer.tokens[-1 - len(d) : -1] != d:
                    raise ValueError("Invalid description placement")
            target = article.body[2:]
            k = placement(d, target)
            sets = groups(article, k, info, first)
            held = bool(int(info["held"]))
            scores = {
                name: judge.grade(a, target, k, len(d)) for name, a in slate.items()
            }
            for group in sets:
                for name in slate:
                    basis = {"suffix": "common", "return": "both", "both": "word"}.get(
                        name, "suffix"
                    )
                    counts.compare(group, name, basis, scores)
            for a, b in (
                ("both", "suffix"),
                ("start", "one_letter"),
                ("start", "aside"),
                ("start", "mirror"),
                ("return", "return_control"),
            ):
                counts.compare(
                    "held_comparisons" if held else "other_comparisons", a, b, scores
                )
        if any(next(src, None) is not None for src in replies.values()):
            raise ValueError("Unused proposals")
    counts.save(folder / "effects.tsv")


def main() -> None:
    """Only run after the statements are complete."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("dev", "test"))
    parser.add_argument(
        "method", choices=(*seat.BASES, *(name + "_masked" for name in seat.BASES))
    )
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.part != "dev":
        parser.error("Pilot uses dev only")
    score(
        args.part,
        inputs.work(pilot=args.pilot) / args.part / "2" / args.method,
        pilot=args.pilot,
    )


if __name__ == "__main__":
    main()
