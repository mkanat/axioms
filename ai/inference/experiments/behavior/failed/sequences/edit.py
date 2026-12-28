"""Zero one Pythia output weight, remeasure the five words and restore the weight."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

import torch
from ai.inference.experiments.behavior.failed.sequences.audit import (
    CASES,
    PHRASE,
    Observation,
    details,
    verify,
)
from ai.inference.experiments.behavior.failed.sequences.endings import WORDS
from ai.inference.experiments.behavior.failed.sequences.interactions import measure
from ai.inference.experiments.behavior.failed.sequences.model import Reader
from ai.inference.experiments.behavior.failed.sequences.texts import FOX

if TYPE_CHECKING:
    from ai.inference.experiments.behavior.failed.sequences.audit import Answers


def check_logits(reader: Reader, text: str, recorded: Observation) -> None:
    """Check every direct choice again on prefixes ending just before the token."""
    prior, words = reader.words(text)
    if any(len(w) != 1 for w in words):
        raise ValueError("Each word must be one token for the direct check")
    tokens = {i: w[0] for i, w in zip(WORDS, words, strict=True)}
    scores = {}
    for (i, j, p), want in recorded.sheet().direct.items():
        if p not in scores:
            scores[p] = reader.next_scores(
                prior + [v for bit, v in tokens.items() if bit & p]
            )
        diff = scores[p][tokens[i]] - scores[p][tokens[j]]
        if int(diff.sign()) != want:
            raise AssertionError("Logits and subsequence comparisons disagree")


def observe_edit(reader: Reader, word: str, *, batch: int) -> Observation:
    """Read the complete vocabulary before sampling, keeping ties."""
    text = FOX + " " + word
    row = measure(reader, text, batch, kind="subsequences")
    ids = [reader.bos, *reader.encode(text + ", " + FOX)]
    logits = reader.next_scores(ids)
    winner_ids: list[int] = (
        (logits == logits.max()).nonzero().flatten().numpy().tolist()
    )
    token = CASES[word][0]
    value = float(logits[token])
    probability = float(logits.softmax(-1)[token])
    logits[token] = -torch.inf
    result = Observation(
        row, tuple(winner_ids), value - float(logits.max()), probability
    )
    if batch == 1:
        check_logits(reader, text, result)
    return result


def describe(original: Answers, after: Answers) -> list[str]:
    """Describe which sets of answers survive."""
    changed = original.changes(after)
    labels = ["tested"]
    if not any(q.individual() for q in changed):
        labels.append("individual")
    if not any(q.balanced() for q in changed):
        labels.append("equal sizes")
    if not changed:
        labels.append("all groups")
        if original.orders == after.orders:
            labels.append("and orders")
            if original.prior == after.prior:
                labels.append("and priors")
                if original.gap_orders == after.gap_orders:
                    labels.append("and gap orders")
                    if original.direct == after.direct:
                        labels.append("and direct choices")
    if PHRASE in changed:
        labels.append("target flips")
    if changed == {PHRASE} and original.orders == after.orders:
        labels.append("only target")
    return labels


@torch.inference_mode()
def run(
    reader: Reader, word: str, *, sweep: bool, check: bool
) -> dict[str, Observation]:
    """Rerun the whole network after each independent edit in memory."""
    token, selected = CASES[word]
    if (
        reader.encode(" " + word) != [token]
        or reader.encode(",") != [13]
        or reader.encode(" is") != [310]
    ):
        raise ValueError("Use the pinned Pythia-70M tokenizer")
    output = reader.model.get_parameter("embed_out.weight")
    if (
        output.data_ptr()
        == reader.model.get_parameter("gpt_neox.embed_in.weight").data_ptr()
    ):
        raise ValueError("This experiment requires an untied output layer")
    row = output[token]
    saved = row.clone()
    batch = 16 if sweep else 1
    original = observe_edit(reader, word, batch=batch)
    observations = {"original": original}
    details(word, "original", original, original)
    base = original.sheet()
    counts = Counter[tuple[str, str]]()
    for i in range(len(row)) if sweep else selected:
        try:
            row[i] = 0
            result = observe_edit(reader, word, batch=batch)
        finally:
            row[i] = saved[i]
        if not torch.equal(row, saved):
            raise AssertionError("Output weights not restored")
        if i in selected:
            print("Removed", token, i, float(saved[i]))
            details(word, str(i), result, original)
            observations[str(i)] = result
            if check:
                verify(word, i, original, result)
        after = result.sheet()
        for label in describe(base, after):
            counts[(label, "total")] += 1
            counts[(label, "next")] += base.next_word != after.next_word
            counts[(label, "copy")] += base.copy != after.copy
            counts[(label, "both")] += (
                base.next_word != after.next_word and base.copy != after.copy
            )
        if sweep and i % 64 == 63:
            print(word, i + 1, flush=True)
    if observe_edit(reader, word, batch=batch) != original:
        raise AssertionError("Restoring the weights did not restore the scores")
    if sweep:
        print(word, "total, next, copy, both")
        for label in dict.fromkeys(k for k, t in counts):
            print(
                label, *(counts[(label, k)] for k in ("total", "next", "copy", "both"))
            )
    return observations


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--precision", type=int, choices=(16, 32, 64), default=64)
    parser.add_argument("--word", choices=CASES)
    parser.add_argument(
        "--sweep",
        action="store_true",
        help="Try removing every weight in the selected output rows, one at a time",
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.directory.name != "pythia":
        parser.error("Use the Pythia-70M directory named pythia")
    torch.set_num_threads(3)
    dtype = {16: torch.float16, 32: torch.float32, 64: torch.float64}[args.precision]
    model = Reader.load(args.directory, dtype)
    data = {}
    for ending in [args.word] if args.word else CASES:
        results = run(model, ending, sweep=args.sweep, check=args.precision != 16)
        data[ending] = {k: v._asdict() for k, v in results.items()}
    if args.output:
        args.output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
