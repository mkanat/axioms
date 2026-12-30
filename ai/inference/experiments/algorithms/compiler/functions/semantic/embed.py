"""Produce word vectors from a pinned local copy of MiniLM without network calls."""

from __future__ import annotations

import hashlib
import re
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from ai.inference.experiments.algorithms.compiler.functions.semantic import build


def encode(folder: Path) -> None:
    """Mean-pool all unmasked tokens, including the two special tokens."""
    weights = folder / "minilm/model.onnx"
    vocab = folder / "minilm/tokenizer.json"
    for path, digest in (
        (weights, "6fd5d72fe4589f189f8ebc006442dbb529bb7ce38f8082112682524616046452"),
        (vocab, "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037"),
    ):
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(path)
    ort = import_module("onnxruntime")
    tokenizers = import_module("tokenizers")
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    net = ort.InferenceSession(
        str(weights), options, providers=["CPUExecutionProvider"]
    )
    tokenizer = tokenizers.Tokenizer.from_file(str(vocab))
    tokenizer.enable_padding()
    labels = (folder / "words.txt").read_text(encoding="utf-8").splitlines()
    names = [re.sub(r" ?\[n?\d+\]$", "", name) for name in labels]
    blocks = []
    for start in range(0, len(names), 64):
        batch = tokenizer.encode_batch(names[start : start + 64])
        tokens = np.array([x.ids for x in batch], dtype=np.int64)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
        mask = np.array([x.attention_mask for x in batch], dtype=np.int64)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
        (output,) = net.run(
            None,
            {
                "input_ids": tokens,
                "attention_mask": mask,
                "token_type_ids": np.zeros_like(tokens),  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
            },
        )
        vectors = (output * mask[:, :, None]).sum(axis=1)
        vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
        blocks.append(vectors)
    np.save(folder / "vectors.npy", np.concatenate(blocks), allow_pickle=False)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    (folder / "words.txt").write_text(
        "".join(f"{label}\n" for label in build.labels(Path(sys.argv[2]))),
        encoding="utf-8",
    )
    encode(folder)
