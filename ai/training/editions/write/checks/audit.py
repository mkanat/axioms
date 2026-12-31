"""Audit all paired inputs and replay independent votes for selected openings."""

from __future__ import annotations

import argparse
import csv
import re
import subprocess
from collections import Counter
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT = Path("tmp/symbols/editions")
OUT = ROOT / "write" / "checks"
SOURCE = Path(__file__).with_name("replay.cpp")
EDITIONS = ("asv", "bbe", "bsb", "dby", "web", "ylt")
TRANSFERS = ("asv-bsb", "bsb-asv")
DIRECT = [
    "cut",
    "copied",
    "origin_a",
    "origin_b",
    "chosen",
    "steps",
    "changes",
    "equal",
    "align",
    "placed",
    "raw",
    "one",
    "source",
    "single",
    "strong",
    "first",
    "once",
    "direct",
    "copy",
    "seed",
    "pass",
    "origin",
    "training",
    "static",
    "both",
    "old",
    "initial",
    "limited",
    "strong_first",
    "strong_steps",
    "strong_changes",
    "ledger",
]
CONTROLS = ["target", "column", "pivot", "loose", "paired"]
EXTRA = ["ties", "partial", "same"]
METRICS = [
    "all",
    "replayed",
    "long",
    "end",
    "ties",
    "strong_steps",
    "fallback",
    "strong_changes",
    "partial",
    "same",
    "repeated",
]


def compile_check(folder: Path) -> Path:
    """Build the standalone verifier, which includes no writer code."""
    exe = folder / "replay"
    subprocess.run(
        ["g++", "-std=c++20", "-Wall", "-Wextra", "-Werror", "-O3", SOURCE, "-o", exe],
        check=True,
    )
    return exe


def pairs(direction: str, split: str) -> Iterator[tuple[str, list[str]]]:
    """Read the original numbered split directly without the writing pipeline."""
    a, b, *options = direction.split("-")
    if (
        a == b
        or a not in EDITIONS
        or b not in EDITIONS
        or options not in ([], ["words"])
    ):
        raise ValueError(f"Unrecognized direction {direction}")

    def fold(line: str) -> list[str]:
        return [
            token.casefold()
            for token in line.split()
            if not options or token[0].isalnum()
        ]

    with (
        (ROOT / f"{split}.ids").open(encoding="utf-8") as ids,
        (ROOT / f"{split}.{a}.txt").open(encoding="utf-8") as source,
        (ROOT / f"{split}.{b}.txt").open(encoding="utf-8") as target,
    ):
        keys: set[str] = set()
        for key, left, right in zip(ids, source, target, strict=True):
            if key in keys:
                raise ValueError("Repeated row ID")
            keys.add(key)
            yield " ".join(fold(left)), fold(right)


def authored(direction: str) -> Iterator[tuple[str, bool]]:
    """Apply the corpus token spelling conventions to the raw authored pairs."""
    if direction not in TRANSFERS:
        raise ValueError("Unrecognized probe direction")
    # Same token definition as ai/training/corpus/pg19.py.
    form = re.compile(r"[^\W_]+(?:['-][^\W_]+)*|--|[^\w\s]")
    quotes = str.maketrans("\u2018\u2019", "''")
    for name in ("ash", "elm", "fir", "oak"):
        path = SOURCE.parents[1] / "probes" / f"{name}.tsv"
        lines = path.read_text(encoding="utf-8").splitlines()
        if len(lines) != 24:
            raise ValueError("Unexpected probe count")
        for j, line in enumerate(lines, 1):
            key, *texts = line.split("\t")
            if key != f"{name}{j:02}" or len(texts) != 2:
                raise ValueError("Malformed probe")
            x, y = [form.findall(s.casefold().translate(quotes)) for s in texts]
            if direction == "bsb-asv":
                x, y = y, x
            for k in (0, 6):
                yield " ".join(x) + "\t" + " ".join(y[:k]) + "\n", True


def questions(direction: str, split: str) -> Iterator[tuple[str, bool]]:
    """Return each writer input and whether the sample includes it."""
    if split == "probes.start":
        yield from authored(direction)
    elif split.endswith(".start"):
        a = direction.split("-", maxsplit=1)[0]
        base = split.removesuffix(".start")
        with (
            (ROOT / f"{base}.ids").open(encoding="utf-8") as ids,
            (ROOT / f"{base}.{a}.txt").open(encoding="utf-8") as sources,
        ):
            for row, (_, x) in enumerate(zip(ids, sources, strict=True)):
                yield " ".join(x.casefold().split()) + "\t\n", row % 41 == 0
    else:
        i = 0
        for row, (x, y) in enumerate(pairs(direction, split)):
            for width in range(1, len(y) + 1):
                extra = (row % 41 == 0 and width == 6) or (
                    row % 41 == 1 and width == len(y)
                )
                yield x + "\t" + " ".join(y[:width]) + "\n", i % 251 == 0 or extra
                i += 1


def inputs(
    direction: str, split: str, dest: Path, *, complete: bool
) -> tuple[set[int], int]:
    """Reconstruct the samples from scratch. Check every train and eval input."""
    files = ROOT / "write" / direction
    with (
        (files / "train").open(encoding="utf-8") as supplied,
        (dest / "training").open("w", encoding="utf-8") as training,
    ):
        for (x, y), line in zip(pairs(direction, "train"), supplied, strict=True):
            text = x + "\t" + " ".join(y) + "\n"
            if line != text:
                raise ValueError("Training pair mismatch")
            training.write(text)

    selected: set[int] = set()
    n = 0
    with (
        (files / f"{split}.requests").open(encoding="utf-8") as original,
        (dest / "sample").open("w", encoding="utf-8") as requests,
    ):
        for prompt, verify in questions(direction, split):
            if next(original, "") != prompt:
                raise ValueError(f"Request mismatch at opening {n}")
            if complete or verify:
                requests.write(prompt)
                selected.add(n)
            n += 1
        if not n or next(original, None) is not None:
            raise ValueError("Empty or unmatched requests")
    return selected, n


def compare(
    saved: Path, independent: Path, selected: set[int], expected: int
) -> Counter[str]:
    """Compare every selected field, including each decision's first witness."""
    counts: Counter[str] = Counter()
    with (
        saved.open(encoding="utf-8") as observed,
        independent.open(encoding="utf-8") as replayed,
    ):
        saved_rows = csv.DictReader(observed, delimiter="\t", quoting=csv.QUOTE_NONE)
        check = csv.DictReader(replayed, delimiter="\t", quoting=csv.QUOTE_NONE)
        headers = check.fieldnames
        if headers is None:
            raise ValueError("Missing verifier columns")
        columns = tuple(headers)
        if columns not in {tuple(DIRECT + EXTRA), tuple(DIRECT + EXTRA + CONTROLS)}:
            raise ValueError("Unknown verifier columns")
        fields = [f for f in columns if f not in EXTRA]
        if not set(fields).issubset(saved_rows.fieldnames or ()):
            raise ValueError("Missing writer columns")
        for i, wanted in enumerate(saved_rows):
            counts["all"] += 1
            if i not in selected:
                continue
            actual = next(check)
            for field in fields:
                if actual[field] != wanted[field]:
                    raise ValueError(f"Disagreement at opening {i} in {field}")
            counts["replayed"] += 1
            counts["long"] += int(actual["cut"]) in {0, 6}
            counts["end"] += actual["strong"].endswith("[End]")
            for key in (*EXTRA, "strong_steps", "strong_changes"):
                counts[key] += int(actual[key])
            counts["fallback"] += actual["ledger"].count(",-1,")
            counts["repeated"] += int(actual["strong_changes"]) >= 2
        if (
            counts["all"] != expected
            or counts["replayed"] != len(selected)
            or next(check, None) is not None
        ):
            raise ValueError("Different number of predictions")
    return counts


def run(folder: Path, split: str, direction: str, *, complete: bool) -> None:
    """Verify one direction without consuming any earlier study as evidence."""
    files = ROOT / "write" / direction
    selected, expected = inputs(direction, split, folder, complete=complete)
    output = folder / "independent.tsv"
    command = [folder / "replay", folder / "training"]
    with (
        (folder / "sample").open(encoding="utf-8") as questions,
        output.open("w", encoding="utf-8") as results,
    ):
        process = subprocess.run(
            [*command, *([] if complete else ["--controls"])],
            stdin=questions,
            stdout=results,
            stderr=subprocess.PIPE,
            check=True,
        )
    if process.stderr != (files / f"{split}.log").read_bytes():
        raise ValueError("Different training diagnostics")
    counts = compare(files / f"{split}.tsv", output, selected, expected)
    print(split, direction, *(counts[k] for k in METRICS), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "split", choices=["dev", "test", "dev.start", "test.start", "probes.start"]
    )
    parser.add_argument("directions", nargs="*")
    parser.add_argument("--complete", action="store_true")
    flags = parser.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=OUT) as location:
        tmp = Path(location)
        compile_check(tmp)
        tasks = flags.directions or (
            TRANSFERS
            if flags.split == "probes.start"
            else ["-".join(v) for v in permutations(EDITIONS, 2)]
        )
        print("split direction", *METRICS, flush=True)
        for task in tasks:
            run(tmp, flags.split, task, complete=flags.complete)
