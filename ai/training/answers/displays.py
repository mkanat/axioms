"""Blindly mix recorded, constructed and displaced conversational replies."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.answers.dialogue import TEXTS, data, load
from ai.training.answers.discover import OUT, fold
from ai.training.answers.readings import Exchange, hash_text
from ai.training.answers.study import HERE

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.answers.dialogue import Record
    from ai.training.answers.readings import Panel

GENERAL = ("combined", "common", "near", "literal", "joined", "recorded", "displaced")
CONDITIONAL = ("trusted", "common", "near", "copy", "plain", "reverse", "recorded")
SCORES = HERE / "dialogue_scores.tsv"
FOLDER = OUT / "dialogue"
READERS = 20
type Allocation = dict[str, list[Exchange]]


class Case(NamedTuple):
    """One original answer joined to the predictions on its question."""

    record: Record
    recorded: str

    def display(
        self, rules: tuple[str, ...], displaced: str = ""
    ) -> dict[str, Exchange]:
        """Show all answers with identical casing and spacing."""
        q = self.record["question"]
        choices = dict(self.record["choices"], recorded=self.recorded)
        if displaced:
            choices["displaced"] = displaced
        return {k: Exchange(q, choices[k], "") for k in rules if k in choices}


def cases(corpus: str, split: str = "test", source: str = "both") -> Iterator[Case]:
    """Demand the correct record for every exchange, repetitions included."""
    rows = load(split, source, corpus)
    for row, pair in zip(rows, data(split, corpus), strict=True):
        if (
            row["source"] != pair.source
            or row["row"] != pair.row
            or row["question"] != " ".join(fold(pair.question))
            or ("trusted" in row["choices"]) != (row["stage"] == 5)
        ):
            raise ValueError((row, pair))
        yield Case(row, " ".join(fold(pair.answer)))


def unique(corpus: str) -> list[Case]:
    """Keep the first recorded answer per question, then order by question alone."""
    first: dict[str, Case] = {}
    for item in cases(corpus):
        first.setdefault(item.record["question"], item)
    return sorted(first.values(), key=lambda item: hash_text(item.record["question"]))


def panels(corpus: str) -> tuple[Panel, Panel]:
    """Sample by question hash and separately include all stricter transfers."""
    items = unique(corpus)
    group = items[:64]
    general = {
        item.record["question"]: item.display(
            GENERAL, group[(i + 1) % len(group)].record["choices"]["combined"]
        )
        for i, item in enumerate(group)
    }
    trusted = {
        item.record["question"]: item.display(CONDITIONAL)
        for item in items
        if "trusted" in item.record["choices"]
    }
    return general, trusted


def allocate() -> Allocation:
    """Collapse repeated displays even across corpora and panels."""
    pool: dict[str, set[Exchange]] = defaultdict(set)
    for corpus in TEXTS:
        for panel in panels(corpus):
            for prompt, options in panel.items():
                pool[prompt].update(options.values())
    return divide(pool, READERS)


def divide(pool: dict[str, set[Exchange]], readers: int) -> Allocation:
    """Give every display to exactly one reader in each group."""
    all_items = {e for items in pool.values() for e in items}
    if len({e.code() for e in all_items}) != len(all_items):
        raise ValueError("Colliding codes")
    bins: Allocation = defaultdict(list)
    for group in ("a", "b"):
        position = 0
        for q in sorted(pool, key=lambda p: hash_text(group + p)):
            if len(pool[q]) > readers:
                raise ValueError(f"Too many variants of {q!r}")
            for item in sorted(pool[q], key=lambda e: hash_text(group + e.code())):
                bins[f"{group}{position % readers:02d}"].append(item)
                position += 1
    for code, sheet in bins.items():
        sheet.sort(key=lambda item: hash_text(code + item.code()))
        if len({item.question for item in sheet}) != len(sheet):
            raise ValueError(f"Repeated question in sheet {code}")
    return dict(sorted(bins.items()))


def prepare(sheets: Allocation, folder: Path = FOLDER) -> None:
    """Write each independent reading task with codes and no method labels."""
    folder.mkdir(parents=True, exist_ok=True)
    for code, entries in sheets.items():
        with (folder / f"{code}.tsv").open("w", encoding="utf-8") as stream:
            for item in entries:
                print(item.code(), item.question, item.answer, sep="\t", file=stream)
        print(code, len(entries))


def collect(sheets: Allocation, folder: Path = FOLDER, target: Path = SCORES) -> None:
    """Check every score file, then record pairs in display hash order."""
    scores: dict[str, list[int]] = defaultdict(list)
    for code, entries in sheets.items():
        path = folder / f"{code}-scores.tsv"
        lines = path.read_text(encoding="utf-8").splitlines()
        for row, item in zip(lines, entries, strict=True):
            key, score = row.split("\t")
            if key != item.code() or score not in {"0", "1", "2", "3", "4"}:
                raise ValueError((code, item, row))
            scores[key].append(int(score))
    if any(len(pair) != 2 for pair in scores.values()):
        raise ValueError("Incomplete pairs")
    with target.open("w", encoding="utf-8") as stream:
        for key, pair in sorted(scores.items()):
            print(key, *pair, sep="\t", file=stream)
    print(len(scores), "distinct exchanges")


def main() -> None:
    """Generate sheets or check and combine the recorded ratings."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["prepare", "collect"])
    task = prepare if parser.parse_args().step == "prepare" else collect
    task(allocate())


if __name__ == "__main__":
    main()
