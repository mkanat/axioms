"""Fit on projected training letters and redivide whole corpora in row order."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter
from itertools import accumulate, pairwise
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.wordspaces import run

BASE = run.ROOT / "wordspaces/stream"
OUTPUT = run.ROOT / "unspaced"
SPLITS = ("dev", "test", "train")
STRIP = bytes(i for i in range(256) if not 97 <= (i | 32) <= 122 and i != 32)


def project(source: Path, output: Path, work: Path) -> None:
    """Preserve case and every row. Keep reference cuts outside the aligner."""
    output.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    for split in SPLITS:
        reference = output / f"{split}.orig"
        temp = reference.with_suffix(".orig.part")
        letters = work / f"{split}.letters"
        with (
            (source / f"{split}.txt").open("rb") as raw,
            temp.open("wb") as gold,
            letters.open("wb") as unspaced,
        ):
            for row in raw:
                words = row.translate(None, STRIP).split()
                gold.write(b" ".join(words) + b"\n")
                unspaced.write(b"".join(words) + b"\n")
        temp.replace(reference)
        print("Projected", reference, flush=True)


def publish(output: Path, work: Path, split: str) -> None:
    """Reject any missing, added, changed, recased or reassigned letters."""
    target = output / f"{split}.txt"
    partial = work / f"{split}.part"
    rows = words = blank = 0
    with (
        (output / f"{split}.orig").open("rb") as gold,
        (work / f"{split}.letters").open("rb") as raw,
        partial.open("rb") as result,
    ):
        for original, unspaced, inferred in zip(gold, raw, result, strict=True):
            if (
                original.replace(b" ", b"") != unspaced
                or inferred.replace(b" ", b"") != unspaced
                or inferred != b" ".join(inferred.split()) + b"\n"
            ):
                raise ValueError(
                    f"Changed letters or invalid spacing in {split} row {rows}"
                )
            words += inferred.count(b" ") + (inferred != b"\n")
            blank += inferred == b"\n"
            rows += 1
    partial.replace(target)
    print(target, rows, "rows,", blank, "blank,", words, "units", flush=True)


def divide(work: Path, source: Path, target: Path) -> None:
    """Apply the stored training counts to a file of case-preserving letter rows."""
    subprocess.run(
        [
            str(work / "align"),
            "stream",
            str(work / "origins"),
            str(source),
            str(target),
        ],
        check=True,
    )


def segment(source: Path, output: Path, work: Path, *, books: bool = False) -> None:
    """Fit once on training letters and deliver all three splits in source order."""
    if source.resolve() == output.resolve():
        raise ValueError("Select a separate output directory to preserve source data")
    project(source, output, work)
    executable = work / "align"
    run.build(executable)
    subprocess.run(
        [
            str(executable),
            "fit",
            str(work / "train.letters"),
            str(work / "origins"),
            "10" if books else "100",
            "11" if books else "12",
        ],
        check=True,
    )
    for split in SPLITS:
        divide(work, work / f"{split}.letters", work / f"{split}.part")
        publish(output, work, split)


def predict(work: Path, prompts: list[str]) -> list[str]:
    """Use the frozen origins to divide new prompts preserving their case."""
    if not (work / "origins").is_file():
        raise FileNotFoundError(f"Run segmentation first to create {work / 'origins'}")
    with TemporaryDirectory(dir=work) as tmp:
        source = Path(tmp) / "letters"
        target = Path(tmp) / "inferred"
        with source.open("wb") as rows:
            for prompt in prompts:
                rows.write(prompt.encode().translate(None, STRIP + b" ") + b"\n")
        divide(work, source, target)
        return target.read_text(encoding="ascii").splitlines()


def score(
    output: Path,
    split: str,
    *,
    predictions: Path | None = None,
    outside: set[bytes] | None = None,
) -> None:
    """Score saved rows after inference, including internal capitalized words."""
    gaps, words, capitals = run.Counts(), run.Counts(), run.Counts()
    remaining = run.Counts()
    total = exact = 0
    with (
        (output / f"{split}.orig").open("rb") as gold,
        ((predictions or output) / f"{split}.txt").open("rb") as inferred,
    ):
        for original, predicted in zip(gold, inferred, strict=True):
            if original.replace(b" ", b"") != predicted.replace(b" ", b""):
                raise ValueError("Letters differ between original and predicted rows")
            reference = original.split()
            edges = list(accumulate(map(len, reference), initial=0))
            cuts = list(accumulate(map(len, predicted.split()), initial=0))
            gaps.add(
                len(set(edges[1:-1]).intersection(cuts[1:-1])),
                max(0, len(cuts) - 2),
                max(0, len(edges) - 2),
            )
            spans = set(pairwise(cuts))
            correct = len(spans.intersection(pairwise(edges)))
            words.add(correct, len(spans), len(reference))
            if outside is not None and original.replace(b" ", b"").lower() in outside:
                remaining.add(correct, len(spans), len(reference))
            for i, word in enumerate(reference):
                if i and word[:1].isupper():
                    capitals.original += 1
                    capitals.correct += (edges[i], edges[i + 1]) in spans
            if reference:
                total += 1
                exact += original == predicted
    print(output, split)
    print("Gaps", gaps.show())
    print("Words", words.show())
    print(
        "Capitalized after first",
        capitals.correct,
        "/",
        capitals.original,
        f"({100 * capitals.correct / max(1, capitals.original):.2f}%)",
    )
    print("Exact nonempty rows", exact, "/", total)
    if outside is not None:
        print("Words outside repeated rows", remaining.show())


def overlap(work: Path, split: str) -> set[bytes]:
    """Count exact repeated unspaced rows among the fitted and all training rows."""
    with (work / f"{split}.letters").open("rb") as source:
        pending = Counter(row.lower() for row in source if row != b"\n")
    count = fitted = letters = 0
    with (work / "train.letters").open("rb") as source:
        for row in source:
            letters += len(row) - 1
            count += pending.pop(row.lower(), 0)
            if letters <= 400_000_000:
                fitted = count
    print("Nonempty rows also in fitted / all training", fitted, "/", count)
    return set(pending)


def main() -> None:
    """Generate a segmented corpus or inspect new prompts with its frozen counts."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=("tatoeba", "structured", "wiki", "books"))
    parser.add_argument("--source", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--work", type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--prompt", action="append")
    action.add_argument("--score", choices=SPLITS)
    args = parser.parse_args()
    work = args.work or BASE / args.corpus
    if args.score:
        outside = overlap(work, args.score) if args.score != "train" else None
        score(args.output or OUTPUT / args.corpus, args.score, outside=outside)
    elif args.prompt:
        for answer in predict(work, args.prompt):
            print(answer)
    else:
        segment(
            args.source or run.ROOT / args.corpus,
            args.output or OUTPUT / args.corpus,
            work,
            books=args.corpus == "books",
        )


if __name__ == "__main__":
    main()
