"""Restore interior divisions while holding every proposed letter fixed."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.unspaced_titles.bare import RAW
from ai.training.unspaced_titles.run import OUT
from ai.training.unspaced_titles.score import letters, predictions
from ai.training.unspaced_titles.spread import ALTERNATE
from ai.training.wordspaces.stream import divide

if TYPE_CHECKING:
    from pathlib import Path


class Witness(NamedTuple):
    """One way of dividing a spelling, with distinct training row evidence."""

    words: str
    rows: int
    first: int
    left: int
    right: int

    @property
    def independent(self) -> bool:
        """Require differing neighbors on both sides across training articles."""
        return self.left >= 0 and self.right >= 0


def load(path: Path) -> dict[str, list[Witness]]:
    """Group all observed complete readings of each requested spelling."""
    forms: dict[str, list[Witness]] = defaultdict(list)
    with path.open(encoding="ascii") as stream:
        for line in stream:
            words, count, first, left, right = line.split("\t")
            forms[letters(words)].append(
                Witness(words, int(count), int(first), int(left), int(right))
            )
    return forms


def choose(base: str, forms: list[Witness]) -> str:
    """Prefer more distinct rows, keeping the initial answer if tied."""
    best = max(forms, key=lambda item: (item.rows, item.words == base), default=None)
    return best.words if best else base


def alternatives(
    base: str,
    readings: list[Witness],
    position: tuple[int, int],
    isolated: str,
    spread: str,
) -> tuple[str, dict[str, str]]:
    """Compare the different sources of divisions without accessing hidden labels."""
    mass = letters(base)
    witnessed = [r for r in readings if r.independent]
    strongest = max((r.rows for r in readings), default=0)
    group = "abstain" if not base else "none"
    if witnessed:
        group = "varied"
    elif strongest:
        group = "repeated" if strongest > 1 else "once"
    strength, cut = position
    pair = mass[:cut] + " " + mass[cut:]
    answers = {
        "raw": base,
        "isolated": isolated,
        "spread": spread,
        "reuse": choose(base, readings),
        "varied": choose(base, witnessed),
        "ends3": pair if strength >= 3 else base,
        "ends8": pair if strength >= 8 else base,
        "combined": choose(pair if strength >= 8 else isolated, witnessed),
    }
    if any(letters(text) != mass for text in answers.values()):
        raise ValueError("Modified name")
    return group, answers


def capitals(line: str, opener: str, name: str) -> str:
    """Give one separate control the original capitalization of each letter."""
    start = len(opener) if line.lower().startswith(opener) else 0
    text = line[start : start + len(name)]
    if text.lower() != name:
        raise ValueError("Changed opening")
    return "".join(
        (" " if i and c.isupper() else "") + c.lower() for i, c in enumerate(text)
    )


def freeze(split: str) -> None:
    """Retry the same divider with a candidate title alone between row edges."""
    forms = load(OUT / "forms.tsv")
    ends: dict[str, tuple[int, int]] = {}
    with (OUT / "ends.tsv").open(encoding="ascii") as cuts:
        for line in cuts:
            name, variety, position = line.split("\t")
            ends[name] = (int(variety), int(position))
    source = OUT / f"{split}.names"
    with source.open("w", encoding="ascii") as stream:
        for row in predictions(split, "inferred"):
            print(letters(row["raw"]), file=stream)
    divide(RAW, source, source.with_suffix(".alone"))
    divide(ALTERNATE, source, source.with_suffix(".other"))
    with (
        (RAW / f"{split}.letters").open(encoding="ascii") as leads,
        source.with_suffix(".alone").open(encoding="ascii") as alone,
        source.with_suffix(".other").open(encoding="ascii") as other,
        (OUT / f"{split}.restore.tsv").open("w", encoding="ascii") as output,
    ):
        writer = csv.writer(output, delimiter="\t", lineterminator="\n")
        trials = zip(predictions(split, "inferred"), leads, alone, other, strict=True)
        for i, (trial, lead, primary, alternate) in enumerate(trials):
            base = trial["raw"]
            mass = letters(base)
            evidence = forms.get(mass, [])
            support = ends.get(mass, (0, 0))
            group, answers = alternatives(
                base, evidence, support, primary.strip(), alternate.strip()
            )
            answers["capital"] = capitals(lead, trial["skip"], mass)
            if i == 0:
                writer.writerow(("row", "group", "strength", *answers))
            writer.writerow((i, group, support[0], *answers.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("splits", nargs="+", choices=("dev", "test"))
    for candidate in parser.parse_args().splits:
        freeze(candidate)
