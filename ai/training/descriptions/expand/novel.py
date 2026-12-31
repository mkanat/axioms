"""Check proposed sixes touching a transferred placement against all prior prose and labels."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, fields
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.exposure import Seen
from ai.training.descriptions.expand import cards, effects, inputs, ledger, project

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.descriptions.expand.inputs import Words


METHODS = ("forward", "reciprocal", "confirmed", "reciprocal_col", "together")


class Earlier(NamedTuple):
    """Look for a whole run, then for single written Masses."""

    prose: bool
    short: bool
    new_mass: bool


def check(seen: Seen, seq: Words) -> Earlier:
    """Require absence from both prose and descriptions for a completely new word."""
    return Earlier(
        seen.prose.contains(seq),
        seen.description.contains(seq),
        any(
            not seen.prose.identify(w) and not seen.description.identify(w) for w in seq
        ),
    )


@dataclass(slots=True)
class Outcome:
    """Count all full offers, including wrong ones."""

    n: int = 0
    six: int = 0
    absent: int = 0
    correct_absent: int = 0
    novel: int = 0
    correct_novel: int = 0
    joined: int = 0
    correct_joined: int = 0
    fresh: int = 0
    correct_fresh: int = 0
    differs: int = 0
    correct_differs: int = 0

    def add(self, prior: Earlier, *, hit: bool, copy: bool, width: bool) -> None:
        """Distinguish a new run copied from the prompt and a new combination."""
        self.n += 1
        self.six += hit
        self.absent += not prior.prose
        self.correct_absent += hit and not prior.prose
        novel = not prior.prose and not prior.short
        self.novel += novel
        self.correct_novel += novel and hit
        self.joined += novel and not copy
        self.correct_joined += novel and not copy and hit
        self.fresh += prior.new_mass
        self.correct_fresh += prior.new_mass and hit
        self.differs += width and novel and not copy
        self.correct_differs += width and novel and not copy and hit


def compare(part: str, cut: int, folder: Path, *, pilot: bool) -> None:
    """Evaluate opportunities already selected by a closed ledger."""
    records: list[tuple[str, Words, bool, bool, bool]] = []
    confirmed: Counter[str] = Counter()
    seen = Seen(pilot=pilot)
    words = cards.vocabulary(inputs.index(pilot=pilot), folder)
    historical = None if pilot or not cut else effects.Screen.read(part)
    with (folder / "new.examples").open("w", encoding="utf-8") as out:
        earlier: dict[Words, Earlier] = {}
        for row, article, _, _ in project.rows(part, cut, folder, pilot=pilot):
            if article is None:
                continue
            target = article.body[cut : cut + 6]
            absent = False
            if historical:
                absent = "new_six" in effects.repetitions(article, cut, historical)
            for name in METHODS:
                answer = row.proposals[name]
                reply = answer.answer(words, str(article.number), cut)
                hit = reply.tokens == target and len(target) == 6
                confirmed[name] += hit and absent
                if answer.position == ledger.MISSING or reply.status != "limit":
                    continue
                text = reply.tokens
                copy = effects.contains(article.d, text) or effects.contains(
                    article.body[:cut], text
                )
                width = answer.inserted != answer.removed
                records.append((name, text, hit, copy, width))
                if hit and (absent or not historical):
                    if text not in earlier:
                        earlier[text] = check(seen, text)
                    if historical and earlier[text].prose:
                        raise ValueError("Disagreement with the full prose scan")
                    if not earlier[text].short and not earlier[text].prose and not copy:
                        print(
                            name,
                            article.number,
                            answer.donor,
                            answer.left,
                            answer.inserted,
                            answer.removed,
                            answer.cut,
                            " ".join(article.d),
                            " ".join(article.body[:cut]),
                            " ".join(text),
                            sep="\t",
                            file=out,
                        )
        for key in sorted({s for _, s, *_ in records} - earlier.keys()):
            earlier[key] = check(seen, key)
    summarize(folder, records, earlier, confirmed if historical else None)


def summarize(
    folder: Path,
    records: list[tuple[str, Words, bool, bool, bool]],
    earlier: dict[Words, Earlier],
    confirmed: Counter[str] | None,
) -> None:
    """Cross-check the independent scan before reporting counts."""
    totals: dict[str, Outcome] = defaultdict(Outcome)
    for name, text, hit, copy, width in records:
        totals[name].add(earlier[text], hit=hit, copy=copy, width=width)
    if confirmed is not None:
        for name in METHODS:
            if totals[name].correct_absent != confirmed[name]:
                raise ValueError("Novel answer without a recorded placement")
    with (folder / "exposure.tsv").open("w", encoding="ascii", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        labels = [f.name for f in fields(Outcome)]
        writer.writerow(("method", *labels))
        for name, total in sorted(totals.items()):
            writer.writerow((name, *(getattr(total, k) for k in labels)))
    print(folder, len(records), "offers covering", len(earlier), "distinct sixes")


def main() -> None:
    """Look for prior text only after generation."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("dev", "test"))
    parser.add_argument("--cut", type=int, choices=inputs.CUTS, default=8)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.part != "dev":
        parser.error("The pilot has only dev")
    folder = inputs.work(pilot=args.pilot) / args.part / str(args.cut)
    compare(args.part, args.cut, folder, pilot=args.pilot)


if __name__ == "__main__":
    main()
