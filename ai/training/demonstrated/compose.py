"""Try a replacement, a whole-row revision or a movement on your own English."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.demonstrated.alignment import LIMIT, derive, extract, load, ordered
from ai.training.demonstrated.choice import (
    Positions,
    choose,
    context,
    proposals,
    rewrite,
)
from ai.training.demonstrated.motion import demonstrated
from ai.training.demonstrated.sensitivity import predict
from ai.training.demonstrated.trace import Trace, names
from ai.training.demonstrated.transfer import Inventory

if TYPE_CHECKING:
    from ai.training.demonstrated.alignment import Corpus, Text


def tokens(text: str) -> Text:
    """Use exactly the training tokenizer and folding convention."""
    return tuple(tokenize(text).casefold().split())


def parse(line: str) -> tuple[Text, int, int]:
    """Optionally mark one interval of whole tokens with square brackets."""
    if "[" not in line and "]" not in line:
        return tokens(line), 0, 0
    before, _, rest = line.partition("[")
    marked, _, after = rest.partition("]")
    if line.count("[") != 1 or line.count("]") != 1 or "]" not in rest:
        raise ValueError("Mark a single interval with matching square brackets")
    left, old, right = tokens(before), tokens(marked), tokens(after)
    if not 1 <= len(old) <= LIMIT or left + old + right != tokens(
        before + marked + after
    ):
        raise ValueError(f"Mark one through {LIMIT} whole tokens")
    return left + old + right, len(left), len(old)


def movement(text: Text, train: Corpus) -> None:
    """Show the original rule and the check without priority for exact copying."""
    options = predict(Inventory(demonstrated(train, train.direct)), text)
    for method, label in (
        ("fixed", "Original preference"),
        ("origins", "Without copy preference"),
    ):
        if method in options:
            print(label, " ".join(options[method].result), sep="\t")
        else:
            print(label, "No proposal", sep="\t")


def replace(
    sample: tuple[Text, int, int], train: Corpus, *, broad: bool, trace: bool
) -> None:
    """Show both marked and unmarked first choices on the same input."""
    text, at, width = sample
    seeds = extract(train.rows, train.direct)
    table = derive(seeds, 2)
    choices = proposals(table, 2, clean=not broad)
    positions = Positions()
    if width:
        span = context(text, at, width)
        answer = choose(span, choices, positions, "signed")
        print("Eligible replacements", len(choices.get(span.old, ())), sep="\t")
        if answer:
            pair = ordered(span.old, answer)
            print(
                "Marked revision",
                " ".join(text[:at] + answer + text[at + width :]),
                sep="\t",
            )
            print("Exchange", names(pair), "pass", table[pair].depth)
            if trace:
                print("Tatoeba, CC BY 2.0 FR. Text tokenized and case folded.")
                Trace(train, seeds, table).explain(pair)
    action = rewrite(text, choices, positions, "signed")
    if action:
        i, x, y = action
        print(
            "Unmarked revision", " ".join(text[:i] + y + text[i + len(x) :]), sep="\t"
        )
    else:
        print("Unmarked revision", "No proposal", sep="\t")


def main() -> None:
    """Read a single input, using the same two passes as the primary test."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source", help="Optionally put [brackets] around a replacement site."
    )
    parser.add_argument(
        "--broad", action="store_true", help="Allow shared spelling and contractions."
    )
    parser.add_argument(
        "--trace",
        action="store_true",
        help="Print original evidence for a marked revision.",
    )
    parser.add_argument(
        "--move", action="store_true", help="Change the order of the existing words."
    )
    args = parser.parse_args()
    try:
        sample = parse(args.source)
    except ValueError as e:
        parser.error(str(e))
    if args.move and (sample[2] or args.broad or args.trace):
        parser.error("Use --move on a plain unmarked input")
    if not sample[2] and args.trace:
        parser.error("Use --trace with a marked interval")
    train = load("train")
    if args.move:
        movement(sample[0], train)
    else:
        replace(sample, train, broad=args.broad, trace=args.trace)


if __name__ == "__main__":
    main()
