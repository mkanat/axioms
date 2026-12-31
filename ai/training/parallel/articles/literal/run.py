"""Count direct literal continuation controls using all article training rows."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.articles.prepare import DEST as ARTICLES
from ai.training.parallel.articles.origins import END, LIMIT, OUT, prompts

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from ai.training.parallel.articles.origins import Prompt

DEST = OUT / "literal"
NAMES = ("greedy3", "greedy12", "whole3", "whole12")
INDICES = tuple(ARTICLES / "index" / f"{j:02d}" for j in range(4))


def build_counter(folder: Path) -> Path:
    """Compile the sequential reader and literal enumeration rules."""
    exe = folder / "count"
    subprocess.run(
        [
            "g++",
            "-O3",
            "-std=c++20",
            Path(__file__).with_name("count.cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    return exe


def check(sequence: str, width: int) -> None:
    """Require a stop at the first End or after the full horizon."""
    if not width:
        if sequence:
            raise ValueError("Output without alignment")
        return
    words = sequence.split()
    if (
        not words
        or END in words[:-1]
        or len(words) > LIMIT
        or (len(words) < LIMIT and words[-1] != END)
    ):
        raise ValueError(f"Invalid continuation {sequence!r}")


def format_results(raw: Path, keys: list[tuple[int, int]], output: Path) -> None:
    """Attach request identifiers and keep the initial widths separately."""
    widths: list[Counter[int]] = [Counter(), Counter()]
    with (
        raw.open(encoding="utf-8") as rows,
        output.open("w", encoding="utf-8") as result,
        output.with_suffix(".widths.tsv").open("w", encoding="utf-8") as trace,
    ):
        print("row", "cut", *NAMES, sep="\t", file=result)
        print("row", "cut", "local", "extended", sep="\t", file=trace)
        for key, line in zip(keys, rows, strict=True):
            a, b, *answers = line.removesuffix("\n").split("\t")
            pair = int(a), int(b)
            if not (0 <= pair[0] <= 3 and pair[0] <= pair[1] <= 12):
                raise ValueError("Incorrect widths")
            if pair[0] < 3 and pair[1] != pair[0]:
                raise ValueError("Inconsistent fallback")
            for counts, width in zip(widths, pair, strict=True):
                counts[width] += 1
            for text, width in zip(answers, pair * 2, strict=True):
                check(text, width)
            print(*key, *answers, sep="\t", file=result)
            print(*key, *pair, sep="\t", file=trace)
    print("Initial widths", widths)


def predict(openings: Iterable[Prompt], indices: Sequence[Path], output: Path) -> None:
    """Expose just the folded opening to the enumerator and preserve every key."""
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        folder = Path(tmp)
        exe = build_counter(folder)
        source = folder / "openings"
        raw = folder / "predictions"
        keys: list[tuple[int, int]] = []
        with source.open("w", encoding="utf-8") as data:
            for q in openings:
                keys.append(q.key())
                print(" ".join(q.start).casefold(), file=data)
        subprocess.run([exe, source, raw, folder, *indices], check=True)
        format_results(raw, keys, output)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    split = cli.parse_args().split
    predict(prompts(split), INDICES, DEST / f"{split}.tsv")
