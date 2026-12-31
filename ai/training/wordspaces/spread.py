"""Check sensitivity to row order in the eight-million-letter recounts."""

from __future__ import annotations

import argparse
import subprocess
from typing import TYPE_CHECKING

from ai.training.wordspaces import run, stream

if TYPE_CHECKING:
    from pathlib import Path


def spread(source: Path, target: Path, start: int) -> None:
    """Redistribute complete fitted rows without changing the initial counts."""
    rows: list[bytes] = []
    letters = 0
    with source.open("rb") as training:
        for row in training:
            if letters + len(row) - 1 > 400_000_000:
                break
            letters += len(row) - 1
            rows.append(row)
    stride = (letters + 7_999_999) // 8_000_000
    print(
        "Stride",
        stride,
        "starting at",
        start,
        "over",
        len(rows),
        "rows,",
        letters,
        "letters",
        flush=True,
    )
    with target.open("wb") as out:
        for position in range(start, start + stride):
            out.writelines(rows[position % stride :: stride])


def compare(corpus: str, start: int) -> None:
    """Rescore the same held-out letter rows with this change alone."""
    source = stream.BASE / corpus
    work = source / ("spread" if start == 0 else f"spread{start}")
    work.mkdir(exist_ok=True)
    training = work / "train.letters"
    spread(source / "train.letters", training, start)
    run.build(work / "align")
    subprocess.run(
        [str(work / "align"), "fit", str(training), str(work / "origins"), "100", "12"],
        check=True,
    )
    for split in ("dev", "test"):
        stream.divide(work, source / f"{split}.letters", work / f"{split}.txt")
        stream.score(stream.OUTPUT / corpus, split, predictions=work)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=("tatoeba", "structured"))
    parser.add_argument("--start", type=int, default=0)
    args = parser.parse_args()
    compare(args.corpus, args.start)
