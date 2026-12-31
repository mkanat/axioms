"""Change the requested city while keeping the source and the place fixed."""

from __future__ import annotations

import argparse
import json
from dataclasses import replace
from hashlib import sha256
from itertools import batched
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple, override

from ai.training.facts.encyclopedia import WORK, Projection, segments
from ai.training.facts.run import CONTRAST, TEMPLATE, cue_positions, masses, winners

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.facts.run import Evidence, Relation, Scores

PHRASING = Path(__file__).parents[2] / "phrasing"
FILES = ((PHRASING, 30), (PHRASING / "descriptions", 25))
SOURCES = ("structured", "encyclopedia")
OUT = WORK / "contrast"
type Predictions = dict[str, list[str]]


class Place(NamedTuple):
    """One visible origin and the qualifier from the prior experiments."""

    name: str
    group: str

    @classmethod
    def from_prompt(cls, prompt: str) -> Place:
        """Restore the short form used in the original search for capitals."""
        left, right = TEMPLATE.split("[]")
        if not prompt.startswith(left) or not prompt.endswith(right):
            raise ValueError(f"Unexpected first wording {prompt!r}")
        name = prompt[len(left) : -len(right)].removeprefix("the ")
        for qualifier, group in (
            ("US state of ", "state"),
            ("Canadian province of ", "province"),
        ):
            if name.startswith(qualifier):
                return cls(name.removeprefix(qualifier), group)
        return cls(name, "other")


def places() -> list[Place]:
    """Use the visible prompts alone. The reference files are for scoring."""
    result = []
    for folder, count in FILES:
        lines = (folder / "prompts.tsv").read_text(encoding="utf-8").splitlines()
        if len(lines) != 16 * count:
            raise ValueError("Expected four panels of four prompts per subject")
        for group in batched(lines[-4 * count :], 4):
            place = Place.from_prompt(group[0])
            if not all(place.name in s for s in group):
                raise ValueError("Subject absent from an earlier prompt")
            result.append(place)
    if len({x.name for x in result}) != 55:
        raise ValueError("Expected 55 different subjects")
    return result


def role(data: Evidence, text: str, cues: set[str], present: set[str]) -> None:
    """Count signed positions locally. Require absence of X across a whole row."""
    for line in segments(text):
        found = cues.intersection(line.casefold().split())
        if found:
            row = masses(line)
            for cue in found:
                for y, d in cue_positions(row, cue):
                    offsets = data.roles[(cue, y)]
                    if d in offsets:
                        offsets[d].intersection_update(present)
                    else:
                        offsets[d] = present.copy()


class Screen(Projection):
    """Use the same discovery in both runs, then optionally exclude entire rows."""

    blocked: set[str] | None = None

    @override
    def rows(self) -> Iterator[str]:
        """Keep local windows. Drop other segments of cue articles from transfer."""
        if self.blocked is None:
            yield from super().rows()
            return
        names = {x: " " + x.casefold() + " " for x in self.subjects}
        rejected = 0
        for article in self.articles():
            words = article.casefold().split()
            if self.blocked.isdisjoint(words):
                yield from segments(article)
            else:
                rejected += 1
                text = " " + " ".join(words) + " "
                present = {x for x, name in names.items() if name in text}
                role(self.data, article, self.blocked, present)
        print("excluded articles", rejected, flush=True)


def row(scores: dict[str, Scores]) -> Predictions:
    """Retain all tied answers. A blank is an empty list."""
    return {name: winners(values) for name, values in scores.items()}


def combine(
    table: Projection, subjects: list[str], first: Relation, second: Relation
) -> Iterator[tuple[str, Predictions]]:
    """Swap the cue origin of Y while all other positions remain unchanged."""
    reverse = replace(first, cue=second.cue)
    for x, result in table.predict(subjects, first, reverse):
        answers = row(result)
        if answers.pop("other_transfer") != answers["transfer"]:
            raise ValueError("Changing the cue altered transfer alone")
        if answers.pop("other_asymmetric") != answers["asymmetric"]:
            raise ValueError("Changing the cue altered asymmetric evidence")
        yield x, answers


def study(
    source: Path, subjects: list[str], folder: Path, *, article: bool
) -> Iterator[tuple[str, Predictions, Predictions]]:
    """Discover both orders without the subjects and transfer on common rows."""
    table = Screen(source, folder, set(subjects), ends=True)
    [one], [two] = table.discover([TEMPLATE, CONTRAST], [subjects])
    if (one.cue, two.cue) != ("capital", "largest"):
        raise ValueError("Unexpected change of cues")
    if article:
        table.blocked = {one.cue, two.cue}
    table.gather([one, two])
    first = combine(table, subjects, one, two)
    second = combine(table, subjects, two, one)
    for (x, a), (y, b) in zip(first, second, strict=True):
        if x != y or a["presence"] != b["presence"]:
            raise ValueError("The two requests do not share their evidence")
        yield x, a, b


def path(source: str, *, article: bool) -> Path:
    """Keep a separate digest for each source and screening condition."""
    return OUT / (source + ("-article" if article else "-segment") + ".jsonl")


def save(source: str, *, article: bool) -> None:
    """Record the choices before comparison with either reference."""
    subjects = [p.name for p in places()]
    target = path(source, article=article)
    table = WORK.parent / source / "train.txt"
    OUT.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=OUT) as folder, target.open("w", encoding="utf-8") as f:
        for x, a, b in study(table, subjects, Path(folder), article=article):
            print(json.dumps((x, a, b), sort_keys=True, ensure_ascii=False), file=f)
    print(sha256(target.read_bytes()).hexdigest(), target, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    parser.add_argument("--article", action="store_true")
    args = parser.parse_args()
    save(args.source, article=args.article)
