"""Check the paper's token comparisons against the actual logits of each head."""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from importlib import import_module
from itertools import batched, combinations
from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import patch

import torch
from ai.inference.experiments.behavior.failed.judgments.analyze import (
    TRIPLES,
    four,
    triangles,
)
from ai.inference.experiments.behavior.failed.judgments.words import WORDS, questions
from ai.inference.experiments.behavior.failed.witness.verify import verify_files
from ai.inference.experiments.compression.tokens.basis import Fact, reduce_facts
from torch.nn import functional

if TYPE_CHECKING:
    from ai.inference.experiments.behavior.failed.judgments.analyze import Answers
    from torch import Tensor

QUESTIONS = tuple(q for triple in TRIPLES for q in questions(*triple))
_PAIR = {frozenset(p): i for i, p in enumerate(combinations(WORDS, 2))}
_EDGES = {
    (a, b, c): (_PAIR[frozenset((a, b))], _PAIR[frozenset((a, c))])
    for a, b, c in QUESTIONS
}


@torch.inference_mode()
def scores(path: Path, dtype: torch.dtype) -> Tensor:
    """Collect the scaled, masked scores entering each real attention softmax."""
    verify_files(path)
    tok = import_module("tokenizers").Tokenizer.from_file(str(path / "tokenizer.json"))
    ids: dict[str, int] = {}
    for word in WORDS:
        (ids[word],) = tok.encode(" " + word).ids
    if len(set(ids.values())) != len(ids):
        raise ValueError("Expected distinct token IDs")
    sequences = []
    for a, b, c in QUESTIONS:
        for x, y in ((b, c), (c, b)):
            sequence: list[int] = tok.encode(f" {x} {y} {a}").ids
            if sequence != [ids[x], ids[y], ids[a]]:
                raise ValueError(
                    "Each sequence must contain exactly these three tokens"
                )
            sequences.append(sequence)
    model, info = import_module("transformers").AutoModelForCausalLM.from_pretrained(
        path,
        local_files_only=True,
        trust_remote_code=False,
        dtype=dtype,
        use_safetensors=True,
        attn_implementation="eager",
        output_loading_info=True,
    )
    if any(info.values()):
        raise ValueError("Unexpected checkpoint parameters")
    model.eval().requires_grad_(requires_grad=False)
    parts = []
    for batch in batched(sequences, 128):
        # Forward every call unchanged. Read its arguments after the forward.
        with patch.object(functional, "softmax", wraps=functional.softmax) as spy:
            output = model.gpt_neox(
                torch.tensor(batch), use_cache=False, output_attentions=True
            )
        raw = torch.stack([call.args[0] for call in spy.call_args_list])
        # The pinned eager implementation normalizes in FP32 in both runs.
        if raw.shape != (6, len(batch), 8, 3, 3) or not torch.equal(
            raw.softmax(-1, dtype=torch.float32).to(dtype),
            torch.stack(output.attentions),
        ):
            raise ValueError("Captured scores do not reproduce the attention tensors")
        parts.append(raw[:, :, :, 2, :2])
    values = torch.cat(parts, dim=1).transpose(1, 2)
    if not values.isfinite().all():
        raise ValueError("Nonfinite candidate score")
    return values.reshape(6, 8, len(QUESTIONS), 2, 2)


def stable(values: Tensor) -> tuple[Answers, Counter[str]]:
    """Keep only the same strict token winner across both display orders."""
    answers: Answers = {}
    count: Counter[str] = Counter()
    pairs: list[list[list[float]]] = values.numpy().tolist()
    for q, ((b, c), (swapped_c, swapped_b)) in zip(QUESTIONS, pairs, strict=True):
        if b == c or swapped_b == swapped_c:
            count["tie"] += 1
        elif (b > c) == (swapped_b > swapped_c):
            answers[q] = q[1] if b > c else q[2]
        else:
            count["first" if b > c else "second"] += 1
    return answers, count


def replay(answers: Answers, *, local: bool = False) -> tuple[int, Answers]:
    """Rebuild from retained premises, optionally reasoning at one anchor at a time."""
    retained = 0
    predicted: Answers = {}
    for anchor in WORDS if local else (None,):
        keys = [q for q in QUESTIONS if anchor is None or q[0] == anchor]
        supplied = []
        for q in keys:
            if q in answers:
                x, y = _EDGES[q]
                supplied.append(Fact(x, y) if answers[q] == q[1] else Fact(y, x))
        facts = reduce_facts(len(WORDS), supplied).facts
        retained += len(facts)
        # The reader gets the retained questions and judgments only.
        reader = reduce_facts(len(WORDS), facts)
        for q in keys:
            inferred = reader.compare(*_EDGES[q])
            if inferred is not None:
                predicted[q] = q[1] if inferred < 0 else q[2]
    if not answers.items() <= predicted.items():
        raise ValueError("Lost a stable answer")
    return retained, predicted


def fallback(predicted: Answers, values: Tensor) -> str:
    """Check both fixed position defaults against every original strict choice."""
    if (values[(..., 0)] == values[(..., 1)]).any():
        return ""
    for first in (True, False):
        choices = []
        for q in QUESTIONS:
            if q in predicted:
                # In the reversed display the same token occupies the other slot.
                choices.append((predicted[q] == q[1], predicted[q] == q[2]))
            else:
                choices.append((first, first))
        if torch.equal(torch.tensor(choices), values[(..., 0)] > values[(..., 1)]):
            return "first" if first else "second"
    return ""


def summarize(values: Tensor) -> dict[str, int | str | None]:
    """Report one head's Selection, withheld predictions and joint order checks."""
    data, counts = stable(values)
    tri = triangles(data, baseline=False)
    sets = four(data)
    consistent = sets["global_consistent"]
    premises = outside = local = None
    default = ""
    if consistent:
        premises, predicted = replay(data)
        outside = len(predicted) - len(data)
        default = fallback(predicted, values)
        local, independent = replay(data, local=True)
        if default and fallback(independent, values) != default:
            raise ValueError("Fixed-anchor baseline did not recover the displays")
    return {
        "stable": len(data),
        "tie": counts["tie"],
        "first": counts["first"],
        "second": counts["second"],
        "triangles": tri["complete"],
        "invalid": tri["invalid"],
        "correct": tri["correct"],
        "wrong": tri["wrong"],
        "missing_target": tri["missing_target"],
        "quartets": sets["complete"],
        "bad_quartets": sets["complete_invalid"],
        "cross_anchor": sets["complete_cross_anchor"],
        "consistent": int(consistent),
        "premises": premises,
        "local": local,
        "outside": outside,
        "fallback": default,
    }


def _examples(raw: Tensor) -> None:
    """Show the two score pairs in display order for each example in the notes."""
    for layer, head, words in (
        (2, 1, ("cat", "dog", "human")),
        (0, 3, ("cat", "dog", "human")),
        (0, 2, ("dog", "car", "desk")),
        (0, 0, ("apple", "orange", "desk", "moon")),
    ):
        for triple in combinations(words, 3):
            for q in questions(*triple):
                pair = raw[(layer, head, QUESTIONS.index(q))]
                print(layer, head, *q, pair.numpy().tolist(), file=sys.stderr)


def main() -> None:
    """Write per-head CSV to stdout and the example measurements to stderr."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--float64", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(4)
    raw = scores(args.directory, torch.float64 if args.float64 else torch.float32)
    _examples(raw)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    for layer, heads in enumerate(raw):
        for head, values in enumerate(heads):
            result = summarize(values)
            if not layer and not head:
                writer.writerow(("layer", "head", *result))
            writer.writerow((layer, head, *result.values()))


if __name__ == "__main__":
    main()
