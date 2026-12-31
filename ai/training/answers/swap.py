"""Test whether a candidate needs its own observed role, keeping prevalence fixed."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.answers.discover import OUT, discover, observations, recognize
from ai.training.answers.readings import hash_text
from ai.training.answers.report import correct, references
from ai.training.answers.run import Writer
from ai.training.answers.study import questions
from ai.training.completion.index import ROOT, Index

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.answers.discover import Words
    from ai.training.answers.roles import Offer

type Inventory = dict[Words, Offer]
type Partition = list[list[Words]]
type Assignment = dict[Words, float]
GROUPS = ("exact", "close", "size", "case")
REPEATS = 20


def buckets(items: Inventory, mode: str) -> Partition:
    """Preserve word count and case, varying how closely two frequencies must match."""
    pool: dict[tuple[int, ...], list[Words]] = defaultdict(list)
    for k, item in items.items():
        base = (len(k), int(any(w[0].isupper() for w in item.words)))
        size, count = item.size, item.witnesses
        condition = {
            "exact": (size, count),
            "close": (size.bit_length(), count.bit_length()),
            "size": (size.bit_length(),),
            "case": (),
        }
        pool[(*base, *condition[mode])].append(k)
    return list(pool.values())


def permute(items: Inventory, groups: Partition, n: int) -> Assignment:
    """Rotate roles one place in each independently hashed group, keeping ties."""
    changed: Assignment = {}
    for group in groups:
        order = sorted(group, key=lambda k: hash_text(f"{n} {' '.join(k)}"))
        for i, k in enumerate(order):
            changed[k] = items[order[(i + 1) % len(order)]].normal
    return changed


def mean(items: Inventory, groups: Partition) -> Assignment:
    """Erase word identity within each frequency and case condition."""
    result: Assignment = {}
    for group in groups:
        value = sum(items[k].normal for k in group) / len(group)
        for key in group:
            result[key] = value
    return result


def prepare(*, wide: bool) -> tuple[Writer, list[Words], list[Assignment]]:
    """Compute original decisions and the fixed part of every score."""
    english = Index(ROOT / "tatoeba" / "index")
    text = Index(ROOT / "structured" / "index")
    rows = list(observations())
    frames = discover(rows)
    prompts = list(questions("places"))
    frame, _ = recognize(frames, prompts[0])
    writer = Writer(english, text, rows, frame, wide=wide)
    items = writer.options.options
    witnesses = []
    original = []
    for prompt in prompts:
        _, echo = recognize(frames, prompt)
        request = writer.ask(prompt, echo)
        original.append(request.chosen["combined"].word)
        witnesses.append(
            {
                k: count.together / (1 + items[k].size) ** 0.5
                for k, count in request.witnesses.items.items()
            }
        )
    return writer, original, witnesses


def save(target: Path, *, wide: bool) -> None:
    """Intervene without changing the candidates, case, frequencies or contacts."""
    writer, original, witnesses = prepare(wide=wide)
    items = writer.options.options
    refs = references()

    def compare(mode: str, identity: str, values: Assignment) -> None:
        responses = []
        for i, (ref, choices) in enumerate(zip(refs, witnesses, strict=True)):
            highest = max(
                (
                    (strength * values[k], items[k].witnesses, k)
                    for k, strength in choices.items()
                ),
                default=(0.0, 0, ()),
            )
            answer = highest[2] if highest[0] > 0 else ()
            if identity == "real" and answer != original[i]:
                raise ValueError((ref, answer, original[i]))
            response = writer.render(tuple(ref.city.split()), answer) if answer else ""
            responses.append(correct(ref, response))
        changed = sum(items[k].normal != values[k] for k in original)
        print(
            mode,
            identity,
            changed,
            sum(responses),
            *(int(v) for v in responses),
            sep="\t",
            file=output,
        )

    with target.open("w", encoding="utf-8") as output:
        compare("all", "real", {k: item.normal for k, item in items.items()})
        for mode in GROUPS:
            groups = buckets(items, mode)
            compare(mode, "mean", mean(items, groups))
            for n in range(REPEATS):
                compare(mode, str(n), permute(items, groups, n))


def main() -> None:
    """Repeat candidate-side interventions on the same city panel after scoring."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wide", action="store_true")
    wide = parser.parse_args().wide
    target = OUT / ("swap-wide.tsv" if wide else "swap.tsv")
    save(target, wide=wide)
    data = [
        line.split("\t") for line in target.read_text(encoding="utf-8").splitlines()
    ]
    print(target, "original", data[0][3])
    for mode in GROUPS:
        subsets = [row for row in data if row[0] == mode]
        changes = [int(row[2]) for row in subsets[1:]]
        matches = [int(row[3]) for row in subsets[1:]]
        print(
            mode,
            "changed roles",
            sum(changes) / len(changes),
            "hits",
            min(matches),
            sum(matches) / len(matches),
            max(matches),
            "averaged roles",
            subsets[0][3],
        )


if __name__ == "__main__":
    main()
