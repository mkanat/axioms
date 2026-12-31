"""Align the longest observed suffix and write literal continuations."""

from __future__ import annotations

import argparse
import csv
import subprocess
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.corpus.encyclopedia import tokenize
from ai.training.recurrence.openings import Vocab
from ai.training.recurrence.survey import DIRECTORY, compile_program

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

SOURCE = ROOT / "encyclopedia"
INDEX = SOURCE / "index"
OUT = DIRECTORY / "suffix"


def generate(requests: Path, output: Path, *, all_cuts: bool = False) -> None:
    """Use only the lead index and the visible portions of the shared prompts."""
    OUT.mkdir(parents=True, exist_ok=True)
    exe = compile_program("suffix/write")
    flags = ["--all"] if all_cuts else []
    subprocess.run([exe, INDEX, requests, output, *flags], check=True)


def openings(split: str, destination: Path) -> None:
    """Materialize every nonempty prefix, never passing a future token to the writer."""
    vocab = Vocab(INDEX)
    with (
        (SOURCE / f"{split}.txt").open(encoding="utf-8") as source,
        destination.open("w", encoding="ascii") as out,
    ):
        for i, line in enumerate(source):
            text = ""
            for q, x in enumerate(vocab.encode(line), 1):
                text += " " + str(x)
                out.write(f"{i} {q}{text}\n")


def run(split: str, *, all_cuts: bool = False) -> None:
    """Run the registered subset or the two fixed controls on unrestricted openings."""
    OUT.mkdir(parents=True, exist_ok=True)
    if all_cuts:
        request = OUT / f"{split}.all.requests"
        openings(split, request)
        generate(request, OUT / f"{split}.all", all_cuts=True)
    else:
        generate(DIRECTORY / "encyclopedia" / f"{split}.requests", OUT / split)


def predict(prefixes: Iterable[Sequence[int]]) -> list[dict[str, str]]:
    """Accept positive training IDs, assigning new spellings higher IDs or -1."""
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        paths = Path(tmp)
        request = paths / "visible"
        with request.open("w", encoding="ascii") as stream:
            for r, words in enumerate(prefixes):
                if not words or 0 in words:
                    raise ValueError("Expected a nonempty prefix without End")
                print(
                    r,
                    len(words),
                    *(x if x > 0 else 2**32 - 1 for x in words),
                    file=stream,
                )
        generate(request, paths / "answers")
        with (paths / "answers.tsv").open(encoding="ascii") as f:
            return list(csv.DictReader(f, delimiter="\t"))


def show(prompts: Sequence[str]) -> None:
    """Print folded completions for text prompts, showing End and abstention."""
    v = Vocab(INDEX)
    answers = predict(v.encode(tokenize(p)) for p in prompts)
    for p, data in zip(prompts, answers, strict=True):
        print(p)
        print(data["width"], "final positions in", data["pages"], "pages")
        for name in ("whole", "column", "refresh"):
            words = [v.words[int(x)] or "[End]" for x in data[name].split()]
            if len(words) < 6 and (not words or words[-1] != "[End]"):
                words.append("[abstain]")
            print(name, *words)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", nargs="?", choices=["dev", "test"])
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--prompt", action="append")
    args = parser.parse_args()
    if args.prompt and not (args.split or args.all):
        show(args.prompt)
    elif args.split and not args.prompt:
        run(args.split, all_cuts=args.all)
    else:
        parser.error("Specify a split or --prompt followed by text")
