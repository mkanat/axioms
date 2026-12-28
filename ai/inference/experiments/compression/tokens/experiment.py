"""Compile a token Similarity task from a local language model checkpoint."""

from __future__ import annotations

import argparse
import hashlib
from importlib import import_module
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

import torch
from ai.inference.experiments.behavior.failed.judgments.words import WORDS
from ai.inference.experiments.compression.tokens.learn import (
    check_runtime,
    fit_from_file,
    rows,
)
from ai.inference.experiments.compression.tokens.premises import (
    PAIRS,
    read_premises,
    write_premises,
)
from ai.inference.experiments.compression.tokens.reduce import (
    distances,
    mismatches,
    remove_columns,
    satisfies,
)

if TYPE_CHECKING:
    from ai.inference.experiments.compression.tokens.basis import Basis
    from torch import Tensor

_MODELS = {
    "pythia": (
        "gpt_neox.embed_in.weight",
        "ebfa4e2f18696ebd83716a0d39fe2c025f2ff8483f72a83ca59c475692fc9d15",
    ),
    "smol": (
        "model.embed_tokens.weight",
        "80521b40281d6ce74e35c9282c22539e75aa0ac8578892b2a59955ef78d55da1",
    ),
    "instruct": (
        "model.embed_tokens.weight",
        "e6bffe7435d7ddc10fd3b9a9efd429dafbacb1cb17015fb5562664e7532bf86e",
    ),
    "gpt2": (
        "wte.weight",
        "248dfc3911869ec493c76e65bf2fcf7f615828b0254c12b473182f0f81d3a707",
    ),
}


def checkpoint(
    directory: Path, words: tuple[str, ...] = WORDS
) -> tuple[Tensor, list[int]]:
    """Select the single-token rows of a pinned input table in their original dtype."""
    key, expected = _MODELS[directory.name]
    path = directory / "model.safetensors"
    with path.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != expected:
            raise ValueError(f"Wrong checkpoint for {directory.name}")
    tokenizer = import_module("tokenizers").Tokenizer.from_file(
        str(directory / "tokenizer.json")
    )
    ids: list[int] = []
    for word in words:
        (token,) = tokenizer.encode(" " + word, add_special_tokens=False).ids
        if token in ids or tokenizer.decode([token]) != " " + word:
            raise ValueError(f"Expected a unique single token for {word!r}")
        ids.append(token)
    with import_module("safetensors").safe_open(path, framework="pt") as model:
        return model.get_tensor(key)[ids], ids


def _export(path: Path, table: Tensor, ids: list[int], reference: list[int]) -> None:
    """Verify the serialized stand-alone layer. It has no dependency on the teacher."""
    io = import_module("safetensors.torch")
    tokens = torch.tensor(ids, dtype=torch.int32)
    io.save_file({"weight": table.contiguous(), "token_ids": tokens}, str(path))
    loaded = io.load_file(str(path))
    restored: Tensor = loaded["weight"]
    if not torch.equal(table, restored) or not torch.equal(tokens, loaded["token_ids"]):
        raise AssertionError("Weight or token ID changed on disk")
    if mismatches(len(ids), reference, distances(rows(restored))):
        raise AssertionError("The replacement changed an exact answer")
    check_runtime(restored, reference)
    print(f"{path.name} {table.nbytes} weight bytes, {path.stat().st_size} file bytes")


def _example(basis: Basis, ids: list[int]) -> None:
    """Display a deduction requiring more than one anchor."""
    print("Token IDs", ids)
    for i, j in combinations(range(len(PAIRS)), 2):
        anchor = set(PAIRS[i]) & set(PAIRS[j])
        if not anchor:
            continue
        path = basis.proof(i, j)
        if len(path) == 2 and anchor.isdisjoint(PAIRS[path[0].second]):
            print("Proof", [(PAIRS[f.first], PAIRS[f.second], f.equal) for f in path])
            return


def experiment(directory: Path, destination: Path, widths: list[int]) -> None:
    """Test column deletion and training from the identical set of premises."""
    table, ids = checkpoint(directory)
    n = len(ids)
    reference = distances(rows(table))
    check_runtime(table, reference)
    result = remove_columns(rows(table))
    basis = result.basis
    print(directory.name, table.dtype, table.shape, table.nbytes, "weight bytes")
    print(len(basis.facts), "premises,", sum(f.equal for f in basis.facts), "ties")
    _example(basis, ids)
    naive = table[:, [i for i in range(table.shape[1]) if i not in result.single]]
    print(
        len(result.single),
        "single deletions, combined errors",
        mismatches(n, reference, distances(rows(naive))),
    )
    less = table[:, list(result.kept)]
    path = destination / f"{directory.name}.csv"
    write_premises(path, basis)
    if set(read_premises(path).facts) != set(basis.facts):
        raise AssertionError("The premises changed on disk")
    compact = fit_from_file(path, widths)
    print(f"Retained {less.shape[1]} columns, learned {compact.shape[1]} new columns")
    for name, layer in [("retained", less), ("learned", compact)]:
        if not satisfies(basis, distances(rows(layer))):
            raise AssertionError("The proposed layer lost a premise")
        _export(
            destination / f"{directory.name}-{name}.safetensors", layer, ids, reference
        )


def main() -> None:
    """Write reduced token tables if requested and always check their execution."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--widths", nargs="+", type=int, default=[7, 8])
    args = parser.parse_args()
    torch.set_num_threads(1)
    with TemporaryDirectory() as tmp:
        destination = args.output or Path(tmp)
        destination.mkdir(parents=True, exist_ok=True)
        for path in args.directories:
            experiment(path, destination, args.widths)


if __name__ == "__main__":
    main()
