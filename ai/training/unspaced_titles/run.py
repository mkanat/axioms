"""Infer article names from learned Masses before consulting any page titles."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import islice
from typing import TYPE_CHECKING

from ai.training.boundaries.run import (
    LIMIT,
    STRIDE,
    Boundary,
    Positions,
    predictions,
)
from ai.training.completion.index import ROOT
from ai.training.wordspaces.stream import OUTPUT

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

SOURCE = OUTPUT / "structured"
OUT = ROOT / "unspaced_titles"
FORMS = {"inferred": "txt", "supplied": "orig"}


def sample(path: Path, offset: int = 0, stride: int = STRIDE) -> Iterator[list[str]]:
    """Keep the same every-sixteenth-row sample after erasing punctuation."""
    with path.open("rb") as stream:
        for line in islice(stream, offset, None, stride):
            words = line.decode("ascii").lower().split()
            if words:
                yield words


def letters_only(letters: str, opener: str, markers: frozenset[str]) -> str:
    """Transfer learned strings to an unspaced row, cutting even inside a name."""
    start = (
        len(opener) if letters.startswith(opener) and len(letters) > len(opener) else 0
    )
    ends = (letters.find(m, start + 1) for m in markers)
    return letters[start : min((p for p in ends if p >= 0), default=start)]


def inside(words: list[str], start: int, count: int) -> str:
    """Restore only proposed interior spaces within a chosen letter span."""
    end = start + count
    position = 0
    pieces: list[str] = []
    for word in words:
        if position >= end:
            break
        if position + len(word) > start:
            pieces.append(word[max(0, start - position) : end - position])
        position += len(word)
    return " ".join(pieces).lower()


@dataclass(frozen=True)
class Rules:
    """Keep the fixed cuts, learned word markers and unspaced controls separate."""

    units: dict[str, Boundary]
    strings: dict[str, Boundary]

    def guess(self, words: list[str]) -> dict[str, str]:
        """Never use given case outside the explicit capitals controls."""
        spans = predictions(words[: LIMIT + 2], self.units)
        result = {key: interval.text(words).lower() for key, interval in spans.items()}
        letters = "".join(words).lower()
        for key, rule in self.strings.items():
            cut = letters_only(letters, rule.opener, rule.markers)
            begin = len(rule.opener) if letters.startswith(rule.opener) else 0
            result[key] = inside(words, begin, len(cut))
        result["skip"] = self.units["edge"].opener
        return result


def discover(path: Path, stride: int = STRIDE) -> Rules:
    """Use the same Start columns and comparisons as the title experiment."""
    second: Counter[str] = Counter()
    following: dict[str, Counter[str]] = defaultdict(Counter)

    def observe() -> Iterator[list[str]]:
        for row in sample(path, 0, stride):
            if len(row) > 1:
                second[row[1]] += 1
            for i in range(1, min(4, len(row) - 1)):
                following[row[i]][row[i + 1]] += 1
            yield row

    table = Positions.observe(observe())
    table.show()
    if not table.first:
        raise ValueError("No training letters")
    main = Boundary.from_table(table)
    extra = Boundary.from_table(table, 8)
    copy = Positions.observe(sample(path, stride // 2, stride))
    rules = {
        "edge": main,
        "eight": extra,
        "one": Boundary.from_table(table, 1),
        "replicate": Boundary.from_table(copy),
        "replicate8": Boundary.from_table(copy, 8),
        "second": Boundary(main.opener, frozenset(w for w, _ in second.most_common(4))),
        "reverse": Boundary(main.opener, frozenset(table.ranked(4, reverse=True))),
        "untrimmed": Boundary("", main.markers),
    }
    joined = frozenset(
        word + other
        for word in main.markers
        for other, _ in following[word].most_common(3)
    )
    raw = {
        "raw": main,
        "raw8": extra,
        "joined": Boundary(main.opener, joined),
    }
    for label, rule in {**rules, **raw}.items():
        print(label, rule.opener, sorted(rule.markers))
    return Rules(rules, raw)


def freeze(path: Path, rules: Rules, output: Path) -> None:
    """Write every guess to disk without reading the other tokenization."""
    output.parent.mkdir(parents=True, exist_ok=True)
    with (
        path.open(encoding="ascii") as stream,
        output.open("w", encoding="ascii") as out,
    ):
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        for i, line in enumerate(stream):
            guesses = rules.guess(line.split())
            if not i:
                writer.writerow(("row", *guesses))
            writer.writerow((i, *guesses.values()))
    print(output, sha256(output.read_bytes()).hexdigest(), flush=True)


def main() -> None:
    """Learn only from the specified spacing and save answers for each split."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("form", choices=FORMS)
    parser.add_argument("splits", nargs="+", choices=("dev", "test"))
    args = parser.parse_args()
    extension = FORMS[args.form]
    rules = discover(SOURCE / f"train.{extension}")
    for split in args.splits:
        freeze(
            SOURCE / f"{split}.{extension}",
            rules,
            OUT / f"{split}.{args.form}.tsv",
        )


if __name__ == "__main__":
    main()
