"""Offer four tokens ending in a four-digit ordinary symbol and explain the positions."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.simple.reading import competition, construct
from ai.training.simple.reading.corpus import fold, words

if TYPE_CHECKING:
    from ai.training.simple.reading.construct import (
        Choice,
        Pattern,
        Question,
        Witnesses,
    )
    from ai.training.simple.reading.corpus import Words


def tokens(text: str) -> Words:
    """Follow the paired corpus's spelling and punctuation conventions."""
    return fold(words(tokenize(text)))


def invented() -> list[construct.Training]:
    """Supply four known alignments with independent evidence for each move."""
    examples = []
    for i, (day, month) in enumerate(
        (("7", "june"), ("7", "june"), ("9", "july"), ("9", "july"))
    ):
        first = f"hall {1001 + i} opened on"
        ordinary = tokens(f"{first} {day} {month} {1900 + i}.")
        simple = tokens(f"{first} {month} {day}, {1900 + i}.")
        examples.append(
            construct.Training(
                first_half=True,
                actual=0,
                proposed=None,
                sources=(
                    construct.window(ordinary, 1, target=False),
                    construct.window(ordinary, 6, target=False),
                ),
                targets=(
                    construct.Target.observe(simple, 1),
                    construct.Target.observe(simple, 7),
                ),
            )
        )
    return examples


def learned(training: list[construct.Training], rule: str) -> construct.Witnesses:
    """Keep the same requirement of two distinct witnessing articles."""
    observed = construct.Observed()
    for article in training:
        observed.add(article, rule)
    return construct.Witnesses.create(observed, 2)


def traces(
    table: Witnesses, q: Question, answer: Choice, *, movement: bool = False
) -> list[Pattern]:
    """Show every highest-supported way to produce the selected three words."""
    if answer.tied or answer.proposal is None:
        return []
    origin, text = answer.proposal
    visible = dict(q.options)[origin]
    prior = construct.support(table.prefix, q.before)
    witnesses = []
    for pattern, n in construct.support(table.source, visible).items():
        if n + prior[pattern] != answer.support:
            continue
        reading = construct.apply(pattern, dict(visible), table.source)
        if (
            reading
            and reading.words == text
            and reading.licensed
            and (not movement or reading.moved)
        ):
            witnesses.append(pattern)
    if not witnesses:
        raise ValueError("Placement has no witness")
    return sorted(witnesses, key=repr)


def show(table: Witnesses, ordinary: str, prefix: str, condition: str) -> None:
    """Report the continuation, its origin, the observation count and the plans."""
    source = tokens(ordinary)
    q = construct.Question.ask(0, source, tokens(prefix))
    alternatives = competition.offers(q, table)
    answer = {
        "any": alternatives.original,
        "change": alternatives.changed,
        "move": alternatives.moving,
    }[condition]
    if answer.tied or answer.proposal is None:
        print(
            "No single answer. Leading proposals tied."
            if answer.tied
            else "No admissible answer."
        )
        return
    position, text = answer.proposal
    print("Next four", *text, source[position], sep="\t")
    print("Source position", position, sep="\t")
    print("Observed positions", answer.support, sep="\t")
    for witness in traces(table, q, answer, movement=condition == "move"):
        print("Placement", *map(repr, witness), sep="\t")


def main() -> None:
    """Apply the constrained question to invented or paired observations."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--toy", action="store_true", help="use just the four invented alignments"
    )
    parser.add_argument("--source", help="ordinary paragraph")
    parser.add_argument("--prefix", help="visible Simple prefix")
    parser.add_argument(
        "--fixed", action="store_true", help="use three literal spellings"
    )
    parser.add_argument("--require", choices=("any", "change", "move"), default="any")
    args = parser.parse_args()
    if not args.toy and not args.source:
        parser.error("Supply --source or try --toy")
    if args.fixed and args.require == "move":
        parser.error("The fixed comparison permits no word movements")
    source = args.source or "Hall 1050 opened on 7 July 1921."
    prefix = args.prefix
    if prefix is None:
        prefix = "Hall 1050 opened on" if args.toy and not args.source else ""
    rule = "fixed" if args.fixed else construct.PRINCIPAL
    training = invented() if args.toy else construct.evidence()
    show(learned(training, rule), source, prefix, args.require)


if __name__ == "__main__":
    main()
