"""Replicate the A intervention on fresh nouns and compare single origins."""

from __future__ import annotations

import argparse
from functools import lru_cache
from typing import TYPE_CHECKING

from ai.training.ambiguous.openings import FOLDER, PANELS, openings
from ai.training.ambiguous.positions import Flexible, Single
from ai.training.ambiguous.run import Focus, Prompt, together
from ai.training.beyond.run import Attempt
from ai.training.beyond.study import Record, record

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from ai.training.beyond.run import Window

ARMS = ("together", "flexible", "single-noun", "single-cue", "single-shared")


def generate(
    writer: Flexible, item: Prompt, context: Callable[[int], Window]
) -> Iterator[Record]:
    """Change requirements only for S1, always choosing S2 as in Together."""
    words = tuple(writer.table.encode(item.text.split()[:-1]))
    x, z = writer.table.encode((item.x, item.cue))
    if x <= 0 or z <= 0:
        for arm in ARMS:
            yield Record(item.case, arm, item.text, item.x, item.cue, "", "", "", "")
        return
    noun, cue = context(x), context(z)
    n, joint = together(writer, x, z)
    blocked = writer.distinctive(words) | {x, z}
    fixed = Focus(x, noun.support, noun.left, noun.right, cue, joint, n, "together")
    for arm in ARMS:
        focus: Focus = fixed
        if arm != "together":
            rule = "together" if arm == "flexible" else arm.removeprefix("single-")
            focus = Single(
                x, noun.support, noun.left, noun.right, cue, joint, n, rule, noun.left
            )
        first = writer.first(focus, words, blocked)
        last = writer.last(fixed, first, blocked) if first else None
        trial = Attempt(x, z, first, last)
        yield record(
            writer,
            item.case,
            item.text,
            "together" if arm == "together" else "first-position",
            trial,
        )._replace(method=arm)


def study(writer: Flexible, panel: str) -> None:
    """Record all five trials for every opening, including missing outputs."""
    items = [
        Prompt(i.case, i.x, i.cue, i.text)
        for i in openings(repeat=True)
        if i.case.startswith(panel + "/")
    ]
    context = lru_cache(maxsize=5)(writer.context)
    FOLDER.mkdir(parents=True, exist_ok=True)
    with (FOLDER / ("new-" + panel + ".tsv.out")).open("w", encoding="utf-8") as out:
        for item in items:
            data = list(generate(writer, item, context))
            for r in data:
                print(*r, sep="\t", file=out)
            out.flush()
            print(item.case, [bool(r.second) for r in data], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=PANELS)
    study(Flexible.open(), parser.parse_args().panel)
