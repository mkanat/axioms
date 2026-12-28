"""Check whether complete token Similarity determines a prompted comparison."""

from __future__ import annotations

import argparse
import hashlib
from importlib import import_module
from pathlib import Path
from typing import TYPE_CHECKING

import torch
from numpy import unique
from torch import nn

if TYPE_CHECKING:
    from torch import Tensor

_CAT, _DOG, _CAR = 5798, 4370, 1113
_TOKENS = 50277
_AXIS = 445
_PROMPTS = (
    "Of the two choices, a dog and a car, a cat is most similar to a",
    "Of the two choices, a car and a dog, a cat is most similar to a",
)
_FILES = {
    "config.json": "002050231a9b1ec3ac77aa6b9b3bbdc4d923f4068a7dd33b8da72a9bd6ad9a43",
    "tokenizer.json": "c24618a1b3e6a38167beff1c72cffd126c3a66254347304b50547d12c5f25624",
    "model.safetensors": "ebfa4e2f18696ebd83716a0d39fe2c025f2ff8483f72a83ca59c475692fc9d15",
}


def verify_files(path: Path) -> None:
    """Check the exact Pythia-70M checkpoint, configuration and tokenizer."""
    for name, expected in _FILES.items():
        with (path / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError(f"Wrong checkpoint file {name}")


def _inputs(path: Path) -> Tensor:
    verify_files(path)
    tok = import_module("tokenizers").Tokenizer.from_file(str(path / "tokenizer.json"))
    n = _TOKENS
    if set(tok.get_vocab().values()) != set(range(n)):
        raise ValueError("Unexpected vocabulary")
    for word, token in ((" cat", _CAT), (" dog", _DOG), (" car", _CAR)):
        if tok.encode(word).ids != [token] or tok.decode([token]) != word:
            raise ValueError(f"Expected a single token for {word!r}")
    ids = torch.tensor([tok.encode(text).ids for text in _PROMPTS])
    expected_ids = torch.tensor([[_DOG, _CAR, _CAT], [_CAR, _DOG, _CAT]])
    if not torch.equal(ids[:, [6, 9, 12]], expected_ids):
        raise ValueError("Prompt and geometry must refer to identical tokens")
    print(
        f"{n} token Entities, {n * (n - 1) * (n - 2) // 2} Similarity questions per table"
    )
    return ids


def _distances(table: Tensor) -> list[int]:
    """Return exact squared distances in units of 2^-48."""
    if table.shape != (50304, 512) or not (table.abs() < 1).all():
        raise ValueError("Unexpected token table or magnitude")
    if not torch.equal(table.half().to(table.dtype), table):
        raise ValueError("Expected binary16 coefficients")
    # The difference of two scaled values has magnitude below 2^25.
    # Summing 512 squares stays below 2^59, within signed int64.
    points = (table[[_CAT, _DOG, _CAR]].float() * 2**24).long()
    distances = [int(x) for x in (points - points.roll(-1, 0)).square().sum(-1)]
    if not distances[0] < distances[1] < distances[2]:
        raise ValueError("The two premises needed for transitivity are absent")
    return distances


def _check_reflection(original: Tensor, reflected: Tensor) -> None:
    """Verify exactly one sign bit flipped in each row, including signed zeros."""
    if len(unique(original[:_TOKENS].half().numpy(), axis=0)) != _TOKENS:
        raise ValueError("Distinct tokens must have distinct points")
    kind = {
        torch.float16: torch.int16,
        torch.float32: torch.int32,
        torch.float64: torch.int64,
    }[original.dtype]
    changed = original.view(kind) ^ reflected.view(kind)
    if (
        changed.count_nonzero() != len(original)
        or not (changed[:, _AXIS] == torch.iinfo(kind).min).all()
    ):
        raise ValueError("The change is not the stated reflection")
    before = _distances(original)
    if before != _distances(reflected):
        raise ValueError("Squared distances changed")
    print(f"cat-dog, dog-car, car-cat squared distances in units of 2^-48  {before}")


def _winner(logits: Tensor) -> int | None:
    """Return the common winner when each order has the same unique maximum."""
    scores, tokens = logits.topk(2, dim=1)
    if (scores[:, 0] > scores[:, 1]).all() and tokens[(0, 0)] == tokens[(1, 0)]:
        return int(tokens[(0, 0)])
    return None


def _report(logits: Tensor, expected: int) -> None:
    """Check the winner over every output and report full softmax probabilities."""
    if _winner(logits) != expected:
        raise ValueError("Expected a strict winner in both display orders")
    scores = logits.topk(2, dim=1).values
    margins = scores[:, 0] - scores[:, 1]
    probabilities = logits.double().softmax(-1)
    for i, text in enumerate(_PROMPTS):
        dog = float(probabilities[(i, _DOG)])
        car = float(probabilities[(i, _CAR)])
        print(f"{text!r}  dog {dog:.8f}  car {car:.8f}  margin {float(margins[i]):.6f}")


@torch.inference_mode()
def verify(path: Path, dtype: torch.dtype, *, all_axes: bool) -> None:
    """Reflect both token tables together, leaving the transformer fixed."""
    ids = _inputs(path)
    api = import_module("transformers")
    model, info = api.AutoModelForCausalLM.from_pretrained(
        path,
        dtype=dtype,
        local_files_only=True,
        trust_remote_code=False,
        use_safetensors=True,
        attn_implementation="sdpa",
        output_loading_info=True,
    )
    if any(info.values()) or model.config.tie_word_embeddings:
        raise ValueError("Expected the untied Pythia checkpoint")
    model.eval().requires_grad_(requires_grad=False)

    def forward() -> Tensor:
        logits: Tensor = model(ids, use_cache=False).logits[:, -1]
        if not logits.isfinite().all():
            raise ValueError("Nonfinite logits")
        return logits

    print(dtype, "original")
    _report(forward(), _DOG)
    # Clone both tables first so the checkpoint stays read-only.
    originals: list[Tensor] = []
    tables: list[Tensor] = []
    for layer in (model.gpt_neox.embed_in, model.embed_out):
        originals.append(layer.weight)
        layer.weight = nn.Parameter(layer.weight.clone(), requires_grad=False)
        tables.append(layer.weight)

    reversals = []
    retained = 0
    for axis in range(512) if all_axes else [_AXIS]:
        for table in tables:
            table[:, axis].neg_()
        logits = forward()
        if axis == _AXIS:
            print("reflected", axis)
            for original, table in zip(originals, tables, strict=True):
                _check_reflection(original, table)
            _report(logits, _CAR)
        winner = _winner(logits)
        if winner == _CAR:
            reversals.append(axis)
        retained += int(winner == _DOG)
        for table in tables:
            table[:, axis].neg_()
    for original, table in zip(originals, tables, strict=True):
        if not torch.equal(original.view(torch.uint8), table.view(torch.uint8)):
            raise ValueError("Restoration failed")
    if all_axes:
        print(
            f"Both orders strictly dog on {retained} axes, strictly car on {len(reversals)} axes {reversals}"
        )


def main() -> None:
    """Run the witness with four CPU threads and a local checkpoint."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument(
        "--dtype", choices=("float64", "float32", "float16"), default="float64"
    )
    parser.add_argument("--all-axes", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(4)
    verify(args.directory, getattr(torch, args.dtype), all_axes=args.all_axes)


if __name__ == "__main__":
    main()
