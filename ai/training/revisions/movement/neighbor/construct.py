"""Try moving whole Collections in fresh prompts, displaying conflicting scopes."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.revisions.movement.neighbor.moving import Changes
from ai.training.revisions.movement.neighbor.positions import Positions
from ai.training.revisions.movement.neighbor.width import WIDTHS, Matrix, locate
from ai.training.revisions.movement.run import Experiment

if TYPE_CHECKING:
    from ai.training.revisions.movement.data import Words
    from ai.training.revisions.movement.neighbor.width import Site


def arrange(source: Words, s: Site, word: str, width: int) -> Words:
    """Keep the unselected old text unchanged at this site."""
    if source[s.at + 1 : s.origin] != s.x or not 1 <= width <= len(s.tail):
        raise ValueError("Wrong prompt")
    return (*source[: s.at], word, *s.tail[:width], *s.x, *source[s.origin + width :])


def demonstrate(lines: list[str], trial: Experiment) -> None:
    """Project the independent training counts once for every prompt in this call."""
    movement = Changes(trial.movements)
    profile = Positions(trial.directory / "neighbor.tsv")
    rows = list(map(tokenize, lines))
    sites = list(locate(iter(rows), movement, profile))
    if not sites:
        print("No eligible movement")
        return
    positions = Matrix(sites)
    positions.learn(trial.paired("train"), movement)
    for s in sites:
        original = tuple(rows[s.number].split())
        print("Prompt", s.number, "at", s.at, *original)
        label = movement.label[s.letter]
        lengths = dict(zip(WIDTHS, positions.lengths(s), strict=True))
        for method in (
            "learned",
            "capitals",
            "relative",
            "cap_related",
            "next_pair",
            "next_one",
        ):
            w = lengths[method]
            print(method, "Y width", w, *arrange(original, s, label, w))
        for w in sorted({s.w, lengths["cap_related"]}):
            counts = positions.meeting.ask(s, w, positions.global_)
            print(
                w,
                "X then Z",
                counts.forward,
                "Z then X",
                counts.reverse,
                "Z elsewhere",
                counts.elsewhere,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paragraph", nargs="+")
    args = parser.parse_args()
    demonstrate(args.paragraph, Experiment("leads"))
