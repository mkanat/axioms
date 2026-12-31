"""Check every constrained decision and paired score from the original openings."""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from sys import intern
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading.audit.inputs import DATA, Opening, corpus, ledger
from ai.training.simple.reading.audit.numbers import choose
from ai.training.simple.reading.verify_construction import placements
from ai.training.simple.reading.verify_construction.scores import (
    METHODS,
    RESULTS,
    Trial,
    validate,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.simple.reading.audit.numbers import Case
    from ai.training.simple.reading.verify_construction.placements import (
        Choice,
        Example,
        Prompt,
        Words,
    )

type Key = tuple[int, str]


def rows(part: str) -> Iterator[tuple[int, Opening]]:
    """Read paired openings, retaining even repeated rows for the novelty check."""
    selected = iter(map(int, corpus(part, "same", "clean")))
    next_row = next(selected, None)
    a, b = (corpus(part, "same", name) for name in ("en.txt", "simple.txt"))
    for i, (ordinary, simple) in enumerate(zip(a, b, strict=True)):
        clean = i == next_row
        yield i, Opening(ordinary.casefold(), simple.casefold(), clean)
        if clean:
            next_row = next(selected, None)
    if next_row is not None:
        raise ValueError(f"Invalid row selection for {part}")


def tokens(line: str) -> Words:
    """Keep every punctuation position in corpus order."""
    return tuple(line.split(" ")) if line else ()


class Split(NamedTuple):
    """Preserve the entire intervention cohort before checking early eligibility."""

    part: str
    cases: dict[int, Trial]
    prompts: dict[int, Prompt]
    saved: dict[Key, list[str]]
    decisions: dict[Key, Choice]


def read(part: str) -> Split:
    """Derive both prompts and check decision coverage and ledger integrity."""
    cases: dict[int, Trial] = {}
    prompts: dict[int, Prompt] = {}
    for row, opening in rows(part):
        case = choose(f"{part}.same.{row}", opening)
        if case is None:
            continue
        item = Trial(
            case,
            tuple(map(intern, tokens(opening.source))),
            tuple(map(intern, tokens(opening.simple))),
        )
        cases[row] = item
        if case.pivot >= 3:
            prefix = item.simple[: case.pivot - 3]
            prompt = placements.Prompt.read(item.source, prefix)
            if prompt != placements.Prompt.read(item.exchanged(), prefix):
                raise ValueError(f"Different visible evidence on {case.key}")
            prompts[row] = prompt
    relative = f"collections/{part}.tsv"
    path = DATA / "reading" / relative
    fingerprint = sha256(path.read_bytes()).hexdigest()
    if (RESULTS / part / "collections.sha256").read_text(encoding="ascii") != (
        f"{fingerprint}  {relative}\n"
    ):
        raise ValueError(f"Wrong ledger digest for {part}")
    saved: dict[Key, list[str]] = {}
    header = "row rule status origin support moved words"
    for row_id, name, *fields in ledger(path, header):
        key = int(row_id), name
        if key in saved:
            raise ValueError(f"Duplicate decision for {part} {key}")
        saved[key] = fields
    if set(saved) != {(i, method) for i in prompts for method in METHODS}:
        raise ValueError(f"Incomplete decisions for {part}")
    return Split(part, cases, prompts, saved, {})


def training(probes: set[Words]) -> tuple[list[Example], set[Words]]:
    """Count only clean training articles and search all openings for exact runs."""
    matches: set[Words] = set()
    data: list[Example] = []
    totals: Counter[str] = Counter()
    for i, article in rows("train"):
        simple = tokens(article.simple)
        framed = ("", *simple, "")
        for k in range(len(simple)):
            triple = framed[k : k + 3]
            if triple in probes:
                matches.add(triple)
        if article.clean:
            data.extend(placements.examples(i, tokens(article.source), simple, totals))
    print("Training", dict(totals), "valid triples", len(data), flush=True)
    return data, matches


def frames(case: Case) -> tuple[Words, Words]:
    """Retain both spellings in the identical two-neighbor context."""
    return (case.left, case.x, case.right), (case.left, case.y, case.right)


def requests(splits: list[Split]) -> set[Words]:
    """Collect novelty and balance checks for use only in scoring."""
    probes: set[Words] = set()
    for split in splits:
        probes.update(tokens(v[-1]) for v in split.saved.values() if v[-1])
        for trial in split.cases.values():
            probes.update(frames(trial.case))
        probes.update(split.cases[row].goal() for row in split.prompts)
    return probes


def compare(split: Split, table: placements.Masks, rule: str) -> None:
    """Check every field, including support on ties and the conservative move flag."""
    for row, prompt in split.prompts.items():
        choice = placements.choose(table, prompt, rule)
        fields = [
            choice.status,
            str(choice.origin),
            str(choice.support),
            str(int(choice.moved)),
            " ".join(choice.text),
        ]
        key = row, rule
        if split.saved[key] != fields:
            raise ValueError(f"Decision differs for {split.part} {key}")
        split.decisions[key] = choice


def replay(parts: list[str]) -> None:
    """Run each treatment with the same articles and check both source versions."""
    splits = list(map(read, parts))
    data, matches = training(requests(splits))
    for rule in (*placements.TABLES, "one"):
        table = placements.build(data, rule)
        methods = ("move", *placements.CONTROLS[1:]) if rule == "move" else (rule,)
        for split in splits:
            for name in methods:
                compare(split, table, name)
        print(rule, len(table.plans), "plans checked", flush=True)
        del table
    del data
    for split in splits:
        if split.decisions.keys() != split.saved.keys():
            raise ValueError("Unchecked decision")
        both = {
            row
            for row, trial in split.cases.items()
            if all(t in matches for t in frames(trial.case))
        }
        validate(split, both, matches)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("parts", choices=("dev", "calibrate"), nargs="+")
    replay(cli.parse_args().parts)
