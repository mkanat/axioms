"""Search fifth tokens for identical premises with opposite phrase answers."""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from importlib import import_module
from math import fsum
from pathlib import Path
from typing import TYPE_CHECKING

import torch
from ai.inference.experiments.behavior.failed.sequences.endings import (
    ALL,
    LOCAL,
    SAMPLES,
    SINGLES,
    TARGET,
    observe,
    verify,
)
from ai.inference.experiments.behavior.failed.sequences.interactions import measure
from ai.inference.experiments.behavior.failed.sequences.model import Reader
from ai.inference.experiments.behavior.failed.sequences.texts import FOX
from ai.inference.experiments.behavior.failed.sequences.trial import exact

if TYPE_CHECKING:
    from collections.abc import Iterator


def sweep(reader: Reader, path: Path) -> Iterator[tuple[str, dict[int, int]]]:
    """Reuse each retained prefix to read every possible final token at once."""
    prior, words = reader.words(FOX)
    tokenizer = import_module("tokenizers").Tokenizer.from_file(
        str(path / "tokenizer.json")
    )
    endings = {}
    for i in range(tokenizer.get_vocab_size()):
        token = tokenizer.decode([i])
        if re.fullmatch(r" [a-z]+", token) and reader.encode(token) == [i]:
            endings[token[1:]] = i
    ids = list(endings.values())
    before = []
    last: list[list[float]] = []
    for removed in range(15):
        kept = [w for j, w in enumerate(words) if not removed & (1 << j)]
        before.append(fsum(reader.likelihoods(prior, kept)))
        prompt = prior + [t for group in kept for t in group]
        last.append(reader.next_scores(prompt).log_softmax(-1)[ids].numpy().tolist())
    # A question removes at most three of the five occurrences.
    for j, word in enumerate(endings):
        row = {str(i + 16): v for i, v in enumerate(before)}
        row.update({str(i): v + last[i][j] for i, v in enumerate(before)})
        yield word, exact(row)


def search(reader: Reader, path: Path) -> None:
    """Count classes of identical evidence that give more than one outcome."""
    counts = [
        defaultdict[(tuple[int, ...], dict[int, list[str]])](dict) for _ in range(4)
    ]
    labels = ("individual", "order", "order and adjacent", "order and all pairs")
    for word, row in sweep(reader, path):
        sheet = observe(row)
        answers = sheet.answers
        keys = [
            tuple(answers[q] for q in SINGLES),
            sheet.order,
            sheet.order + tuple(answers[q] for q in LOCAL if q != TARGET),
            sheet.order + tuple(answers[q] for q in ALL if q != TARGET),
        ]
        for table, key in zip(counts, keys, strict=True):
            table[key].setdefault(answers[TARGET], []).append(word)
    for label, table in zip(labels, counts, strict=True):
        total = errors = conflicts = 0
        example = None
        for group in table.values():
            sizes = list(map(len, group.values()))
            total += sum(sizes)
            errors += sum(sizes) - max(sizes)
            if len(group) > 1:
                conflicts += 1
                if example is None:
                    example = {answer: names[0] for answer, names in group.items()}
        print(
            path.name,
            label,
            total,
            len(table),
            conflicts,
            errors,
            example,
            flush=True,
        )


def retokenize(reader: Reader, data: dict[str, dict[str, float]]) -> None:
    """Rejoin the surviving words before tokenization and repeat every measurement."""
    for text, original in data.items():
        row = {}
        for key in original:
            kept = " ".join(
                w for i, w in enumerate(text.split()) if not int(key) & (1 << i)
            )
            prior, words = reader.words(kept)
            row[key] = fsum(reader.likelihoods(prior, words))
        scores = exact(row)
        if text != FOX:
            first, second = observe(exact(original)), observe(scores)
            print(
                text,
                "changed out of 45",
                len(first.changed(second)),
                "pair choice",
                second.answers[TARGET],
            )


def run(
    path: Path, directory: Path, dtype: torch.dtype, *, scan: bool, control: bool
) -> None:
    """Independently remeasure selected endings with one unpadded input per call."""
    reader = Reader.load(path, dtype)
    if path.name in SAMPLES:
        texts = [FOX, *[FOX + " " + w for w in SAMPLES[path.name]]]
        data = {
            t: {str(k): v for k, v in sorted(measure(reader, t, 1).items())}
            for t in texts
        }
        verify(path.name, data)
        directory.mkdir(parents=True, exist_ok=True)
        (directory / (path.name + "-fox.json")).write_text(
            json.dumps(data, indent=2) + "\n", encoding="utf-8"
        )
        print(path.name, "verified separate examples", flush=True)
        if control:
            retokenize(reader, data)
    if scan:
        search(reader, path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", nargs="+", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--float32", action="store_true")
    parser.add_argument("--scan", action="store_true")
    parser.add_argument(
        "--control",
        action="store_true",
        help="Retokenize shortened sentences in a separate run",
    )
    args = parser.parse_args()
    torch.set_num_threads(4)
    for directory in args.directories:
        run(
            directory,
            args.output,
            torch.float32 if args.float32 else torch.float64,
            scan=args.scan,
            control=args.control,
        )
