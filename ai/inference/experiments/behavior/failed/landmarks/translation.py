"""Test whether the number of retained bank weights depends on the origin."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from importlib import import_module
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING

import torch
from ai.inference.experiments.behavior.failed.senses.ablate import TOPIC
from ai.inference.experiments.behavior.failed.senses.triple import (
    CUES,
    PAIR,
    TARGET,
    deductions,
)
from ai.inference.experiments.behavior.failed.witness.verify import verify_files
from torch import nn

if TYPE_CHECKING:
    from collections.abc import Callable

    from torch import Tensor

SHIFTS = (1 / 32, -1 / 32)


@dataclass(frozen=True)
class Prompt:
    """One anchor comparing two single-token continuations."""

    ids: Tensor
    first: int
    second: int

    def score(self, model: nn.Module) -> Tensor:
        """Read every next-token logit for one unpadded input."""
        output: Tensor = model(self.ids, use_cache=False, logits_to_keep=1).logits[
            (0, -1)
        ]
        if not output.isfinite().all():
            raise ValueError("Nonfinite logit")
        return output.double()

    def gap(self, scores: Tensor) -> float:
        """Report the first candidate's margin, allowing an exact tie."""
        return float(scores[self.first] - scores[self.second])


def _prompts(encode: Callable[[str], list[int]]) -> tuple[int, list[Prompt]]:
    """Use exactly the same bank, lender and shore questions in every condition."""
    tokens = {}
    for word in TARGET:
        (tokens[word],) = encode(" " + word)
    inputs = []
    for pair in CUES:
        for cue, template, anchor in product(pair, TOPIC[:2], TARGET):
            text = template.format(cue=cue, word=anchor)
            ids = encode(text)
            if ids.count(tokens["bank"]) != int(anchor == "bank"):
                raise ValueError("Unexpected bank input")
            p, q = (w for w in TARGET if w != anchor)
            for w in (p, q):
                if encode(text + " " + w) != [*ids, tokens[w]]:
                    raise ValueError("Expected a single token")
            inputs.append(Prompt(torch.tensor([ids]), tokens[p], tokens[q]))
    return tokens["bank"], inputs


def retain(original: Tensor, indices: tuple[int, ...], fill: float) -> Tensor:
    """Replace the other coordinates by the chosen reference value."""
    result = torch.full_like(original, fill)
    if indices:
        result[list(indices)] = original[list(indices)]
    return result


def _baseline(model: nn.Module, prompts: list[Prompt]) -> Tensor:
    """Check the complete unrestricted and restricted scores, including both premises."""
    scores = torch.stack([p.score(model) for p in prompts])
    for i in range(0, len(prompts), 3):
        a, b, c = (prompts[k].gap(scores[k]) for k in range(i, i + 3))
        expected = "lender" if i % 12 < 6 else "shore"
        if b <= 0 or c <= 0 or a == 0 or deductions(a, "bank", "bank") != expected:
            raise AssertionError(
                "A comparison or deduction in the original triple changed"
            )
    return scores


def _differences(original: Tensor, current: Tensor) -> None:
    """Separate numerical drift in full logits from changes in the winning token."""
    print(
        "maximum absolute logit difference",
        float((current - original).abs().max()),
        "unrestricted argmax differences",
        int((current.argmax(dim=1) != original.argmax(dim=1)).sum()),
        flush=True,
    )


def _masks(
    model: nn.Module, row: Tensor, anchors: list[Prompt], shift: float
) -> dict[tuple[int, ...], Tensor]:
    """Only bank prompts read the edited row. Other prompts use a fixed output table."""
    reference = row.clone()
    control: dict[tuple[int, ...], Tensor] = {}
    try:
        for fill in dict.fromkeys((0.0, shift)):
            for kept in ((), (PAIR[0],), (PAIR[1],), PAIR):
                row.copy_(retain(reference, kept, fill))
                gaps = torch.tensor(
                    [
                        (1 if i % 4 < 2 else -1) * p.gap(p.score(model))
                        for i, p in enumerate(anchors)
                    ],
                    dtype=torch.float64,
                )
                print(
                    "fill",
                    fill,
                    "keep",
                    kept,
                    "matches",
                    int((gaps > 0).sum()),
                    "ties",
                    int((gaps == 0).sum()),
                    "least margin",
                    float(gaps.min()),
                    flush=True,
                )
                if fill == shift:
                    control[kept] = gaps
    finally:
        row.copy_(reference)
    return control


def _check_lower_bound(model: nn.Module, row: Tensor, prompt: Prompt) -> None:
    """Use one Necessary answer to rule out every singleton in the original table."""
    original = row.clone()
    try:
        gaps = []
        for j in range(len(row)):
            row.copy_(retain(original, (j,), 0))
            gaps.append(prompt.gap(prompt.score(model)))
        print("best singleton margin on saving money, form 1", max(gaps), flush=True)
        if max(gaps) >= 0:
            raise AssertionError("Recheck the original singleton bound")
    finally:
        row.copy_(original)


@torch.inference_mode()
def experiment(path: Path, dtype: torch.dtype, *, check_minimum: bool) -> None:
    """Add a constant to every input coefficient of a private Pythia copy."""
    verify_files(path)
    tokenizer = import_module("tokenizers").Tokenizer.from_file(
        str(path / "tokenizer.json")
    )
    bank, prompts = _prompts(lambda s: tokenizer.encode(s).ids)
    model = (
        import_module("transformers")
        .AutoModelForCausalLM.from_pretrained(
            path, dtype=dtype, local_files_only=True, attn_implementation="sdpa"
        )
        .eval()
    )
    layer: nn.Embedding = model.get_input_embeddings()
    if (
        model.config.tie_word_embeddings
        or layer.weight.data_ptr() == model.get_output_embeddings().weight.data_ptr()
        or not model.config.use_parallel_residual
        or not isinstance(model.gpt_neox.final_layer_norm, nn.LayerNorm)
    ):
        raise ValueError(
            "Expected Pythia's untied tables, parallel blocks and final normalization"
        )
    original = layer.weight
    layer.weight = nn.Parameter(original.clone(), requires_grad=False)
    try:
        if check_minimum:
            _check_lower_bound(model, layer.weight[bank], prompts[3])
        print(dtype, "translation", 0.0, flush=True)
        baseline = _baseline(model, prompts)
        control = _masks(model, layer.weight[bank], prompts[::3], 0.0)
        for shift in SHIFTS:
            print(dtype, "translation", shift, flush=True)
            layer.weight.copy_(original + shift)
            # Input values are binary16 promoted without loss. This verifies
            # the common translation in exact units, including the padding.
            if not (layer.weight.double() - original.double() == shift).all():
                raise AssertionError("A stored difference changed in translation")
            _differences(baseline, _baseline(model, prompts))
            results = _masks(model, layer.weight[bank], prompts[::3], shift)
            for key, gaps in results.items():
                if not torch.equal(control[key].sign(), gaps.sign()):
                    raise AssertionError("Moving the reference changed a decision")
            print(
                "maximum margin drift with translated fill",
                max(float((control[k] - g).abs().max()) for k, g in results.items()),
            )
    finally:
        layer.weight = original


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pythia", type=Path)
    parser.add_argument("--float64", action="store_true")
    parser.add_argument("--check-minimum", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(4)
    experiment(
        args.pythia,
        torch.float64 if args.float64 else torch.float32,
        check_minimum=args.check_minimum,
    )
