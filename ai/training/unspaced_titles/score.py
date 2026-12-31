"""Score whole names with and without spaces and audit the recoverable spans."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from itertools import accumulate
from typing import TYPE_CHECKING, NamedTuple

from ai.training.boundaries.run import LIMIT
from ai.training.boundaries.run import SOURCE as ACTUAL
from ai.training.unspaced_titles.bare import RAW
from ai.training.unspaced_titles.novelty import project
from ai.training.unspaced_titles.run import OUT, SOURCE
from ai.training.unspaced_titles.spread import ALTERNATE

if TYPE_CHECKING:
    from collections.abc import Iterator

type Row = dict[str, str]
type Table = dict[str, Counter[str]]


class Example(NamedTuple):
    """One evaluation item with identical letters in both segmentations."""

    title: str
    raw: str
    inferred: str
    supplied: str
    novel: bool
    duplicate: bool = False


def letters(text: str) -> str:
    """Return the entire spelling with no separators."""
    return text.replace(" ", "")


def gaps(text: str) -> set[int]:
    """Return the positions of internal spaces counted in letters only."""
    return set(accumulate(map(len, text.split()[:-1])))


def predictions(split: str, mode: str) -> Iterator[Row]:
    """Check numbering even for an empty projection."""
    with (OUT / f"{split}.{mode}.tsv").open(encoding="ascii") as source:
        for n, row in enumerate(csv.DictReader(source, delimiter="\t")):
            if int(row.pop("row")) != n:
                raise ValueError("Missing prediction")
            yield row


def accessible(words: list[str], title: str, skip: str) -> tuple[bool, bool, bool]:
    """Bound what a perfect right edge could recover from these proposed words."""
    target = letters(title)
    if not target:
        return False, False, False
    start = int(len(words) > 1 and words[0] == skip)
    window = words[start : start + LIMIT]
    prefix = "".join(words[start:])
    opening = prefix.startswith(target)
    endings = accumulate(map(len, window))
    unit = opening and len(target) in endings
    names = title.split()
    return opening, unit, window[: len(names)] == names


def scores(methods: Table, form: str, guesses: Row, title: str) -> None:
    """Report both exact decisions and paired changes from the same four markers."""
    target = letters(title)
    base = guesses.get("edge", "")
    for name, value in guesses.items():
        if name == "skip":
            continue
        score = methods[form + " " + name]
        right = bool(target) and letters(value) == target
        exact = right and title == value
        score["n"] += 1
        score["answered"] += bool(value)
        score["letters"] += right
        score["spaces"] += exact
        score["gain"] += right and letters(base) != target
        score["loss"] += bool(target) and not right and letters(base) == target
        if right:
            cuts = gaps(value)
            expected = gaps(title)
            score["correct cuts"] += len(cuts & expected)
            score["all cuts"] += len(cuts)
            score["reference cuts"] += len(expected)


def summarize(
    summary: Table,
    example: Example,
    one: Row,
    two: Row,
) -> None:
    """Group the possibilities and the paired outcomes on the same source rows."""
    title = example.title
    target = letters(title)
    present = bool(target) and target in example.raw
    observed = present and f" {title} " in f" {example.supplied} "
    recognized = present and f" {title} " in f" {example.inferred} "
    access = accessible(example.inferred.split(), title, one["skip"])
    control = accessible(example.supplied.split(), title, two["skip"])
    if not title:
        labels = ["all", "empty title"]
    else:
        width = len(title.split())
        evidence = "new letters" if example.novel else "seen letters"
        labels = [
            "all",
            "single" if width == 1 else "multiple",
            evidence,
            "present" if present else "absent",
        ]
        if width >= 4:
            labels.append("four or more")
        if width > 1:
            labels.append(evidence + " multiple")
        if observed:
            labels.append("given words present")
        if recognized:
            labels.append("inferred words present")
    labels.append("repeated lead" if example.duplicate else "unrepeated lead")
    a = bool(target) and letters(one["edge"]) == target
    b = bool(target) and letters(two["edge"]) == target
    x = a and one["edge"] == title
    y = b and two["edge"] == title
    if (a and not access[1]) or (x and not access[2]):
        raise ValueError("Prediction violated its own maximum reach")
    if (b and not control[1]) or (y and not control[2]):
        raise ValueError("Prediction violated its own maximum reach")
    values = {
        "rows": 1,
        "present": present,
        "recognized": recognized,
        "observed": observed,
        "inferred prefix": access[0],
        "inferred reachable": access[1],
        "inferred spaced": access[2],
        "given prefix": control[0],
        "given reachable": control[1],
        "given spaced": control[2],
        "inferred": a,
        "given": b,
        "inferred exact": x,
        "given exact": y,
        "both letters": a and b,
        "both exact": x and y,
        "first letters": bool(target) and letters(one["first"]) == target,
        "first exact": bool(title) and one["first"] == title,
        "capital letters": bool(target) and letters(one["case"]) == target,
        "capital exact": bool(title) and one["case"] == title,
    }
    for label in labels:
        summary[label].update(values)


def checked(title: str, source: str, learned: str, known: str, record: str) -> Example:
    """Verify the row identities, projected letters and title evidence."""
    if letters(learned) != source or letters(known) != source:
        raise ValueError("Changed letters or misaligned rows")
    label, seen, duplicate = record.rstrip("\n").split("\t")
    if title != label or seen not in {"0", "1"} or duplicate not in {"0", "1"}:
        raise ValueError("Mismatched novelty evidence")
    return Example(
        title,
        source.lower().strip(),
        learned.strip().lower(),
        known.strip().lower(),
        novel=seen == "0",
        duplicate=duplicate == "1",
    )


def score(split: str, *, spread: bool = False) -> None:
    """Check projected letter equality before measuring any choice of boundaries."""
    methods: Table = defaultdict(Counter)
    summary: Table = defaultdict(Counter)
    lengths: Counter[int] = Counter()
    mode = "spread" if spread else "inferred"
    folder = ALTERNATE if spread else SOURCE
    output = OUT / f"{split}.{mode}.audit.tsv"
    with (
        (ACTUAL / f"{split}.titles").open("rb") as titles,
        (ACTUAL / f"{split}.ids").open(encoding="ascii") as ids,
        (RAW / f"{split}.letters").open(encoding="ascii") as raw,
        (folder / f"{split}.txt").open(encoding="ascii") as inferred,
        (SOURCE / f"{split}.orig").open(encoding="ascii") as original,
        (OUT / f"{split}.seen.tsv").open(encoding="ascii") as evidence,
        output.open("w", encoding="ascii") as out,
    ):
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "page",
                "target",
                "seen",
                "present",
                "guess",
                "given",
                "eight",
                "case",
                "raw",
                "joined",
                "inferred",
                "original",
            )
        )
        rows = zip(
            titles,
            ids,
            raw,
            inferred,
            original,
            evidence,
            predictions(split, mode),
            predictions(split, "supplied"),
            predictions(split, "bare"),
            strict=True,
        )
        for line, page, source, learned, known, check, one, two, bare in rows:
            title = project(line)
            item = checked(title, source, learned, known, check)
            target = letters(title)
            if target and item.raw.startswith(target):
                lengths[len(target)] += 1
            summarize(summary, item, one, two)
            scores(methods, mode, one, title)
            scores(methods, "supplied", two, title)
            scores(methods, "bare", bare, title)
            writer.writerow(
                (
                    page.strip(),
                    title,
                    int(not item.novel),
                    int(bool(target) and target in item.raw),
                    one["edge"],
                    two["edge"],
                    one["eight"],
                    one["case"],
                    one["raw"],
                    one["joined"],
                    item.inferred[:120],
                    item.supplied[:120],
                )
            )
    print("Best fixed prefix lengths with hindsight", lengths.most_common(5))
    for table in (methods, summary):
        header = list(next(iter(table.values())))
        print("name", *header, sep="\t")
        for key, counts in table.items():
            print(key, *(counts[k] for k in header), sep="\t")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--spread", action="store_true")
    args = parser.parse_args()
    score(args.split, spread=args.spread)
