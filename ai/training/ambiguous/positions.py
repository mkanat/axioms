"""Change where A can come from or where to find the second sentence."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, replace
from functools import lru_cache
from typing import TYPE_CHECKING, override

from ai.training.ambiguous.openings import FOLDER, openings
from ai.training.ambiguous.run import (
    Focus,
    Prompt,
    Reader,
    arguments,
    display,
    together,
)
from ai.training.beyond.run import Attempt
from ai.training.beyond.study import record

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from ai.training.beyond.run import Frame, Piece, Sites, Window, Words, Writer
    from ai.training.beyond.study import Record

ARMS = ("flexible", "anchored", "switch")


@dataclass
class Single(Focus):
    """Only A can use a single source position, optionally near the cue."""

    eligible: Sites


class Flexible(Reader):
    """Keep B, C and D unchanged, including their separate-book criteria."""

    @override
    def pieces(
        self, window: Window, rows: Sites, frame: Frame, *, named: bool
    ) -> list[Piece]:
        """Apply the source restriction only to the noun-bearing half."""
        if named and isinstance(window, Single):
            rows = window.eligible
            frame = replace(frame, mobile=False)
        return super().pieces(window, rows, frame, named=named)


def anchored(writer: Writer, noun: Window, z: int) -> Sites:
    """Require the actual displayed x in A to be within 40 positions of z."""
    table = writer.table
    sites: Sites = defaultdict(list)
    for words, positions in noun.left.items():
        if words.count(noun.x) != 1:
            continue
        offset = words.index(noun.x) - len(words)
        for comma in positions:
            pos = comma + offset
            a, b = table.starts[table.row(pos) : table.row(pos) + 2]
            if z in table.text[max(a, pos - 40) : min(b - 1, pos + 41)]:
                sites[words].append(comma)
    return sites


def switch(writer: Flexible, fixed: Focus, words: Words, blocked: set[int]) -> Attempt:
    """Use the cue as the source of C and D, retaining the original ranking."""
    first = writer.first(fixed, words, blocked)
    cue = fixed.other
    alternate = replace(fixed, left=cue.left, right=cue.right)
    last = writer.last(alternate, first, blocked) if first else None
    return Attempt(fixed.x, cue.x, first, last)


def confirm(writer: Flexible, trial: Attempt, both: Sites) -> None:
    """Ensure the selected first clause actually used an eligible source."""
    if first := trial.first:
        a = first.words[: first.words.index(writer.comma)]
        if first.sites[0] not in both[a]:
            raise ValueError("Incorrect joint source")


def generate(
    writer: Flexible, item: Prompt, context: Callable[[int], Window]
) -> Iterator[Record]:
    """Hold the ranking fixed even when sourcing C and D from a new origin."""
    words = tuple(writer.table.encode(item.text.split()[:-1]))
    x, z = writer.table.encode((item.x, item.cue))
    if x <= 0 or z <= 0 or x == z or words.count(x) != 1 or words.count(z) != 1:
        raise ValueError("Expected known, distinct marked words once each")
    noun, cue = context(x), context(z)
    n, joint = together(writer, x, z)
    blocked = writer.distinctive(words) | {x, z}
    fixed = Focus(x, noun.support, noun.left, noun.right, cue, joint, n, "together")
    both = anchored(writer, noun, z)
    for arm in ARMS:
        if arm == "switch":
            trial = switch(writer, fixed, words, blocked)
            check_as = "move"
        else:
            focus = Single(
                x,
                noun.support,
                noun.left,
                noun.right,
                cue,
                joint,
                n,
                "together",
                both if arm == "anchored" else noun.left,
            )
            trial = writer.continue_one(focus, words, blocked)
            trial.y = z
            check_as = "first-position"
            if arm == "anchored":
                confirm(writer, trial, both)
        yield record(writer, item.case, item.text, check_as, trial)._replace(method=arm)


def study(writer: Flexible, panel: str) -> None:
    """Keep all openings, including those with no possible anchored A."""
    items = [
        Prompt(i.case, i.x, i.cue, i.text)
        for i in openings()
        if i.case.startswith(panel + "/")
    ]
    context = lru_cache(maxsize=5)(writer.context)
    FOLDER.mkdir(parents=True, exist_ok=True)
    path = FOLDER / ("positions-" + panel + ".tsv.out")
    with path.open("w", encoding="utf-8") as out:
        for item in items:
            data = list(generate(writer, item, context))
            for r in data:
                print(*r, sep="\t", file=out)
            out.flush()
            print(item.case, [bool(r.second) for r in data], flush=True)


if __name__ == "__main__":
    args = arguments(__doc__)
    reader = Flexible.open()
    if args.panel == "example":
        example = Prompt(
            "example", args.noun, args.cue, args.prompt.rstrip(". ") + " ."
        )
        display(generate(reader, example, reader.context))
    else:
        study(reader, args.panel)
