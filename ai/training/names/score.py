"""Score the answer and its stopping position, keeping both phrasings together."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from hashlib import sha256
from itertools import starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.definitions.study import questions
from ai.training.names.run import HERE, NAMES, OUT, SOURCES, WRITERS
from ai.training.subjects.report import dev
from ai.training.subjects.study import PANEL as DEVELOPMENT

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ai.training.definitions.study import Trial


class Case(NamedTuple):
    """Prediction made before opening the corresponding reference."""

    test: Trial
    predictions: dict[str, str]

    def correct(self, method: str) -> bool:
        """Require the complete folded spelling, without a continuation."""
        return self.test.expected == self.predictions[method]

    def short(self) -> bool:
        """Check for a nonempty strict prefix of the correct reference."""
        given = self.predictions["base"]
        return bool(given and self.test.expected.startswith(given + " "))

    def possible(self) -> bool:
        """Check whether extending the original interval can reach the reference."""
        longest = self.predictions["all"]
        return (
            self.short()
            and self.predictions["switch"] == "1"
            and (longest + " ").startswith(self.test.expected + " ")
        )


def check_keys() -> None:
    """Open the separate keys only after freezing the label-free responses."""
    labels: list[str] = []
    provenance: list[str] = []
    for writer in WRITERS:
        folder = OUT / writer

        def lines(name: str, root: Path = folder) -> list[str]:
            return (root / f"{name}.tsv").read_text(encoding="utf-8").splitlines()

        raw = lines("key")
        if [q.rsplit("\t", 1)[0] for q in raw] != lines("visible"):
            raise ValueError("The author changed the prompt")
        if len(raw) != 80:
            raise ValueError("Incomplete key")
        labels.extend(raw)
        provenance.extend(lines("sources"))
    for name, expected in (("questions", labels), ("sources", provenance)):
        if (HERE / f"{name}.tsv").read_text(encoding="utf-8").splitlines() != expected:
            raise ValueError("Key changed since unmasking")


def cases(source: str, group: str) -> list[Case]:
    """Align the prompts and answers, verifying paired references."""
    key = DEVELOPMENT / "atlas.tsv" if group == "dev" else HERE / "questions.tsv"
    path = OUT / f"{source}-{group}.tsv"
    print(source, group, sha256(path.read_bytes()).hexdigest())
    with path.open(encoding="utf-8") as stream:
        items = list(
            starmap(
                Case,
                zip(
                    questions(key), csv.DictReader(stream, delimiter="\t"), strict=True
                ),
            )
        )
    for t, r in items:
        if t.prompt != r["prompt"]:
            raise ValueError("Unaligned prediction")
    if group != "dev":
        for (a, _), (b, _) in zip(items[::2], items[1::2], strict=True):
            if a.group != b.group or a.expected != b.expected:
                raise ValueError("Mismatched references")
    return items


def tallies(items: Sequence[Case], method: str, *, paired: bool) -> Counter[str]:
    """Keep losses, repeated guesses, pair scores and rescued answers separate."""
    counts: Counter[str] = Counter()
    for i, item in enumerate(items):
        right = item.correct(method)
        base = item.correct("base")
        counts["n"] += 1
        counts["right"] += right
        counts["changed"] += item.predictions[method] != item.predictions["base"]
        counts["gain"] += right and not base
        counts["loss"] += base and not right
        counts["switch"] += item.predictions["switch"] == "1"
        counts["short"] += item.short()
        counts["possible"] += item.possible()
        if paired and i % 2:
            previous = items[i - 1]
            counts["both"] += right and previous.correct(method)
            counts["same"] += item.predictions[method] == previous.predictions[method]
    return counts


def report(source: str, group: str) -> None:
    """Compare methods for every prompt, then stratify by subject and length."""
    items = cases(source, group)
    paired = group != "dev"
    for method in ("base", "one", *NAMES):
        print(method, dict(tallies(items, method, paired=paired)))
    if not paired:
        return
    older = [
        *dev(),
        *questions(DEVELOPMENT / "atlas.tsv"),
        *questions(DEVELOPMENT / "plain.tsv"),
    ]
    repeats = {t.expected for t in older}
    earlier = {t.prompt.casefold() for t in older}
    print(
        "Repeated prompts",
        sum(c.test.prompt.casefold() in earlier for c in items),
        "references",
        sum(c.test.expected in repeats for c in items),
        "unique answers",
        len({c.test.expected for c in items}),
    )
    bins = {
        "one": [c for c in items if " " not in c.test.expected],
        "long": [c for c in items if " " in c.test.expected],
        "new": [c for c in items if c.test.expected not in repeats],
    }
    for category in sorted({c.test.group for c in items}):
        bins[category] = [c for c in items if c.test.group == category]
    for name, subset in bins.items():
        print(
            name,
            len(subset),
            {
                m: sum(x.correct(m) for x in subset)
                for m in ("base", "title", "tenth", "capital", "capital_end", "all")
            },
        )


def main() -> None:
    """Repeat a scored run or score newly frozen responses."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, nargs="+", default=SOURCES)
    parser.add_argument("--group", choices=("dev", "blind", "test"), default="test")
    args = parser.parse_args()
    if args.group == "blind":
        check_keys()
    for source in args.source:
        report(source, args.group)


if __name__ == "__main__":
    main()
