"""Look up complete proposals from the far end, without author text."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from collections import Counter
from itertools import batched
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.articles.literal.run import (
    DEST,
    INDICES,
    NAMES,
    build_counter,
    check,
)
from ai.training.parallel.articles.origins import END, prompts

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

    from ai.training.parallel.articles.origins import Prompt


class Proposal(NamedTuple):
    """The initial alignment and the complete continuation issued for it."""

    key: tuple[int, int]
    rule: str
    suffix: tuple[str, ...]
    answer: tuple[str, ...]

    def measure(self, counts: list[int]) -> tuple[int, int, int]:
        """Return counts alone and together, then the visible width retained."""
        length = len(self.answer)
        if len(counts) != length + len(self.suffix) or counts != sorted(
            counts, reverse=True
        ):
            raise ValueError("Invalid suffix counts")
        if self.rule.startswith("whole") and not counts[-1]:
            raise ValueError(f"Whole prediction lacks a joint witness for {self!r}")
        retained = sum(bool(n) for n in counts[length:]) if counts[length - 1] else -1
        return counts[length - 1], counts[-1], retained


def proposals(openings: Iterable[Prompt], path: Path) -> Iterator[Proposal]:
    """Take the selected origin and proposed ending for each covered request."""
    with (
        path.open(encoding="utf-8") as predictions,
        path.with_suffix(".widths.tsv").open(encoding="utf-8") as widths,
    ):
        if next(predictions).split() != ["row", "cut", *NAMES]:
            raise ValueError("Incorrect predictions table")
        if next(widths).split() != ["row", "cut", "local", "extended"]:
            raise ValueError("Incorrect widths table")
        for q, line, trace in zip(openings, predictions, widths, strict=True):
            row, cut, *answers = line.removesuffix("\n").split("\t")
            r, k, local, extended = map(int, trace.split())
            if q.key() != (r, k) or (int(row), int(cut)) != q.key():
                raise ValueError("Misaligned request")
            for name, text, width in zip(
                NAMES, answers, (local, extended) * 2, strict=True
            ):
                check(text, width)
                if text:
                    before = tuple(t.casefold() for t in q.start[-width:])
                    yield Proposal(q.key(), name, before, tuple(text.split()))


def realignment(records: list[Proposal], joint: list[bool]) -> None:
    """Isolate changes occurring after the first choice from the same origin."""
    totals: Counter[tuple[str, str]] = Counter()
    for row, hits in zip(batched(records, 4), batched(joint, 4), strict=True):
        short, long, a, b = row
        if short.suffix != long.suffix:
            continue
        if short.answer[0] != long.answer[0] or a.answer != b.answer:
            raise ValueError(
                f"Inconsistent predictions from identical origins at {short.key}"
            )
        for group in ("all", "six"):
            if group == "six" and (short.answer[-1] == END or long.answer[-1] == END):
                continue
            totals[(group, "issued")] += 1
            if short.answer != long.answer:
                totals[(group, "changed")] += 1
            if hits[0] != hits[1]:
                totals[(group, "greedy3" if hits[0] else "greedy12")] += 1
    print(
        "Same initial origin, length, issued, changed, only greedy3 anchored, only greedy12 anchored"
    )
    for group in ("all", "six"):
        print(
            group,
            *(totals[(group, k)] for k in ("issued", "changed", "greedy3", "greedy12")),
        )


def summarize(records: list[Proposal], raw: Path, output: Path) -> None:
    """Report the exact counts for each method with and without End."""
    totals: Counter[tuple[str, str, str]] = Counter()
    joint: list[bool] = []
    with raw.open(encoding="utf-8") as data, output.open("w", encoding="utf-8") as out:
        print("row\tcut\trule\twidth\tend\tanywhere\tanchored\tretained", file=out)
        for p, line in zip(records, data, strict=True):
            any_count, anchored, retained = p.measure(list(map(int, line.split())))
            joint.append(bool(anchored))
            end = p.answer[-1] == END
            state = "anchored" if anchored else "elsewhere" if any_count else "absent"
            totals[(p.rule, "all", state)] += 1
            if not end:
                totals[(p.rule, "six", state)] += 1
            print(
                *p.key,
                p.rule,
                len(p.suffix),
                int(end),
                any_count,
                anchored,
                retained,
                sep="\t",
                file=out,
            )
    realignment(records, joint)
    print("rule length anchored elsewhere absent")
    for name in NAMES:
        for group in ("all", "six"):
            print(
                name,
                group,
                *(
                    totals[(name, group, state)]
                    for state in ("anchored", "elsewhere", "absent")
                ),
            )


def audit(openings: Iterable[Prompt], indices: Sequence[Path], path: Path) -> None:
    """Count every observed suffix of the concatenated alignment and ending."""
    records = list(proposals(openings, path))
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        folder = Path(tmp)
        exe = build_counter(folder)
        source = folder / "proposals"
        raw = folder / "counts"
        with source.open("w", encoding="utf-8") as data:
            for record in records:
                print(*record.suffix, *record.answer, file=data)
        subprocess.run([exe, source, raw, "--audit", *indices], check=True)
        summarize(records, raw, path.with_suffix(".support.tsv"))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    split = cli.parse_args().split
    audit(prompts(split), INDICES, DEST / f"{split}.tsv")
