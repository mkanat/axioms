"""Cross-check negative passage findings in a sequential scan of the training text."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from array import array
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.overlap import UNKNOWN
from ai.training.recurrence.ledger import DATA, SOURCE, numbers, records
from ai.training.recurrence.structure.collect import WORK
from ai.training.recurrence.structure.prefix import openings
from ai.training.recurrence.structure.search import patterns_for

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Seq


def queries(
    directory: Path,
    words: list[str],
    pending: dict[Seq, set[Seq]],
    dest: Path,
) -> list[Seq]:
    """Choose a pair with a rare member for fast checks. Never read postings."""
    want = {words[w] for phrase in pending for w in phrase}
    want.update(
        words[w] for tails in pending.values() for suffix in tails for w in suffix
    )
    codes = {}
    with (directory / "words").open(encoding="utf-8") as f:
        for i, line in enumerate(f):
            word = line.rstrip("\n")
            if word in want:
                codes[word] = i
    counts = array("I", (directory / "counts").read_bytes())

    def encode(seq: Seq) -> Seq:
        return tuple(codes.get(words[w], UNKNOWN) for w in seq)

    result = []
    with dest.open("w", encoding="utf-8") as f:
        for item, tails in sorted(pending.items()):
            middle = encode(item)
            if UNKNOWN in middle:
                continue
            frequencies = [counts[w + 1] - counts[w] for w in middle]
            start = min(
                range(len(item) - 1),
                key=lambda i: sorted(frequencies[i : i + 2]),
            )
            rest = [w for seq in sorted(tails) for w in (len(seq), *encode(seq))]
            print(len(middle), start, *middle, len(tails), *rest, file=f)
            result.append(item)
    return result


def compile_check(exe: Path) -> None:
    """Build the independent scan using the project's C++20 compiler."""
    source = Path(__file__).with_name("check.cpp")
    subprocess.run(
        ["g++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror", source, "-o", exe],
        check=True,
    )


def scan(split: str, pending: dict[Seq, set[Seq]]) -> dict[Seq, tuple[int, int]]:
    """Search training rows in order and keep the earliest hits."""
    words = (SOURCE / "index" / "words").read_text(encoding="utf-8").splitlines()
    words.extend((DATA / f"{split}.new").read_text(encoding="utf-8").splitlines())
    found: dict[Seq, tuple[int, int]] = {}
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        exe = Path(tmp) / "scan"
        table = Path(tmp) / "queries"
        compile_check(exe)
        for part in shards():
            names = queries(part.directory, words, pending, table)
            report = subprocess.check_output(
                [exe, table, part.directory / "text"], text=True
            ).splitlines()
            scanned, rows, tokens, matched = numbers(report.pop())
            if (scanned, rows, tokens, matched) != (
                len(names),
                part.stop - part.first,
                part.tokens,
                len(report),
            ):
                raise ValueError("Incorrect extent of training scan")
            for line in report:
                i, row, start = numbers(line)
                p = names[i]
                found.setdefault(p, (part.global_row(row), start))
                if not pending[p]:
                    del pending[p]
            print(
                part.name,
                scanned,
                "queries",
                rows,
                "rows",
                tokens,
                "tokens",
                matched,
                "observed here,",
                len(found),
                "total",
                flush=True,
            )
    return found


def run(split: str) -> None:
    """Replay every missing P, middle and Y P D Y E claim on all training articles."""
    prompts = openings(split)
    patterns = patterns_for(split)
    reports = list(records(WORK / f"{split}.locations"))
    pending: dict[Seq, set[Seq]] = {p: set() for p in prompts}
    for item, d in zip(patterns, reports, strict=True):
        forbidden = pending.setdefault(item.middle, set())
        if numbers(d["whole"])[0] < 0:
            forbidden.add(item.tail)
    print(len(pending), "distinct prefixes and middles", flush=True)
    found = scan(split, pending)
    for item, d in zip(patterns, reports, strict=True):
        if found.get(item.middle, (-1, -1)) != numbers(d["middle"])[:2]:
            raise ValueError("Different first occurrence of the literal middle")
    with (WORK / f"{split}.replay").open("w", encoding="utf-8") as f:
        for item in prompts:
            print(*found.get(item, (-1, -1)), sep="\t", file=f)
    print("Distinct absent prefixes", len(set(prompts) - found.keys()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
