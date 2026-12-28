"""Test a Collection prediction using previously unseen deletions from the sentence."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from itertools import batched, combinations
from math import fsum
from pathlib import Path

import torch
from ai.inference.experiments.behavior.failed.sequences.model import Reader
from ai.inference.experiments.behavior.failed.sequences.order import triples
from ai.inference.experiments.behavior.failed.sequences.texts import TRIALS, sentences
from ai.inference.experiments.behavior.failed.sequences.trial import mask


def removals(n: int, *, kind: str = "adjacent") -> set[int]:
    """Include all individual premises and just the deletions needed for targets."""
    if kind == "subsequences":
        if n != 5:
            raise ValueError("The exhaustive weight experiment uses five words")
        return set(range(31))
    initial = {0, *(1 << i for i in range(n))}
    initial.update((1 << i) | (1 << j) for i, j in combinations(range(n), 2))
    if kind == "individual":
        return initial
    if kind in {"all-pairs", "contexts"}:
        if n < 6:
            raise ValueError("Three disjoint pairs need six words")
        initial.update(sum(1 << i for i in four) for four in combinations(range(n), 4))
        if kind == "contexts":
            # Each swap of candidate words may leave words out from all three groups.
            initial.update(
                sum(1 << i for i in group) for group in combinations(range(n), 3)
            )
        return initial
    if n == 5:
        # Include the single triple containing no adjacent pair, for endings.py.
        initial.add(0b10101)
    for size in (1, 2):
        for x, y, z in triples(n, size):
            initial.update((mask(x) | mask(y), mask(x) | mask(z)))
    return initial


@torch.inference_mode()
def measure(
    reader: Reader, text: str, batch: int, *, kind: str = "adjacent"
) -> dict[int, float]:
    """Run each retained subsequence with the original word tokens and start."""
    prior, words = reader.words(text)
    by_length = defaultdict[(int, list[tuple[int, list[int]]])](list)
    for removed in sorted(removals(len(words), kind=kind)):
        ids = [
            t for i, word in enumerate(words) if not removed & (1 << i) for t in word
        ]
        by_length[len(ids)].append((removed, ids))
    result = {}
    for sequences in by_length.values():
        for group in batched(sequences, batch):
            ids = torch.tensor([prior + tokens for _, tokens in group])
            logits = reader.model(ids[:, :-1], use_cache=False).logits.double()
            probs = logits.log_softmax(-1).gather(2, ids[:, 1:, None]).squeeze(-1)
            for (removed, _), row in zip(group, probs.tolist(), strict=True):
                result[removed] = fsum(row)
    return result


def run(
    reader: Reader,
    path: Path,
    batch: int,
    texts: tuple[str, ...],
    *,
    kind: str,
) -> None:
    """Save scratch log probabilities separately from the prediction procedure."""
    rows = {}
    for i, text in enumerate(texts):
        rows[text] = measure(reader, text, batch, kind=kind)
        print(path.stem, i + 1, len(rows[text]), text, flush=True)
    path.write_text(json.dumps(rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--float32", action="store_true")
    parser.add_argument("--batch", type=int, default=8)
    evidence = parser.add_mutually_exclusive_group()
    evidence.add_argument(
        "--individual",
        action="store_const",
        dest="kind",
        const="individual",
        help="Measure only the original sentence and one- and two-word deletions",
    )
    evidence.add_argument(
        "--all-pairs",
        action="store_const",
        dest="kind",
        const="all-pairs",
        help="Measure every choice between three disjoint pairs",
    )
    evidence.add_argument(
        "--contexts",
        action="store_const",
        dest="kind",
        const="contexts",
        help="Also measure individual comparisons in the shortened contexts",
    )
    parser.set_defaults(kind="adjacent")
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "--paper", type=Path, help="Select short sentences from this Markdown paper"
    )
    source.add_argument("--text", help="Measure one sentence of at least four words")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(4)
    examples = sentences(args.paper) if args.paper else TRIALS
    if args.kind != "adjacent" and not args.paper:
        examples = TRIALS[2:]
    if args.text is not None:
        if len(args.text.split()) < 4:
            parser.error("Use at least four words")
        examples = (args.text,)
    for directory in args.directories:
        run(
            Reader.load(directory, torch.float32 if args.float32 else torch.float64),
            args.output / (directory.name + ".json"),
            args.batch,
            examples,
            kind=args.kind,
        )
