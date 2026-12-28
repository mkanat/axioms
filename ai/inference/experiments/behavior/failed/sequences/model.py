"""Measure word probabilities on fixed token sequences from local checkpoints."""

from __future__ import annotations

from dataclasses import dataclass
from importlib import import_module
from math import fsum
from typing import TYPE_CHECKING

import torch
from ai.inference.experiments.behavior.failed.sequences.gain import Scores
from ai.inference.experiments.behavior.failed.witness.verify import verify_files
from ai.inference.experiments.compression.tokens.experiment import checkpoint

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from torch import Tensor, nn


@dataclass(frozen=True)
class Reader:
    """Keep the same starting context and token boundaries across all slices."""

    model: nn.Module
    encode: Callable[[str], list[int]]
    bos: int

    @classmethod
    def load(cls, directory: Path, dtype: torch.dtype) -> Reader:
        """Check the pretrained weights and read the local tokenizer."""
        if directory.name == "pythia":
            verify_files(directory)
        else:
            checkpoint(directory)
        tok = import_module("tokenizers").Tokenizer.from_file(
            str(directory / "tokenizer.json")
        )
        model = (
            import_module("transformers")
            .AutoModelForCausalLM.from_pretrained(
                directory,
                dtype=dtype,
                local_files_only=True,
                attn_implementation="sdpa",
            )
            .eval()
        )

        def encode(text: str) -> list[int]:
            ids: list[int] = tok.encode(text, add_special_tokens=False).ids
            return ids

        return cls(model, encode, model.config.bos_token_id)

    def words(self, text: str, carrier: str = "") -> tuple[list[int], list[list[int]]]:
        """Tokenize once. A space before a word stays with that word."""
        pieces = text.split()
        if not pieces or " ".join(pieces) != text:
            raise ValueError("Use single spaces between words")
        leading = self.encode(carrier) if carrier else []
        ids = [
            self.encode((" " if i or carrier else "") + word)
            for i, word in enumerate(pieces)
        ]
        full = carrier + (" " if carrier else "") + text
        if not all(ids) or leading + [x for group in ids for x in group] != self.encode(
            full
        ):
            raise ValueError("The tokenizer joins across a word boundary")
        return leading or [self.bos], ids

    @torch.inference_mode()
    def next_scores(self, ids: list[int]) -> Tensor:
        """Read final logits of one unpadded prefix before any sampling."""
        values: Tensor = self.model(
            torch.tensor([ids]), use_cache=False, logits_to_keep=1
        ).logits[(0, -1)]
        return values.double()

    @torch.inference_mode()
    def likelihoods(self, prior: list[int], words: list[list[int]]) -> list[float]:
        """Score every actual next token and sum within each word."""
        tokens = [x for group in words for x in group]
        inputs = torch.tensor([[*prior, *tokens[:-1]]])
        logits: Tensor = self.model(inputs, use_cache=False).logits[0, len(prior) - 1 :]
        lp = logits.double().log_softmax(dim=1)
        values: list[float] = (
            lp[(torch.arange(len(tokens)), torch.tensor(tokens))].numpy().tolist()
        )
        result = []
        start = 0
        for group in words:
            result.append(fsum(values[start : start + len(group)]))
            start += len(group)
        return result

    def measure(self, text: str, carrier: str = "") -> Scores:
        """One causal forward pass per start supplies all later words."""
        prior, words = self.words(text, carrier)
        return Scores.measured(
            [self.likelihoods(prior, words[i:]) for i in range(len(words))]
        )

    def one_at_a_time(self, text: str) -> Scores:
        """Check every probability in a fresh run that cannot see later tokens."""
        prior, words = self.words(text)
        rows = []
        for i in range(len(words)):
            history = prior.copy()
            row = []
            for word in words[i:]:
                values = []
                for token in word:
                    scores = self.next_scores(history)
                    values.append(float(scores.log_softmax(dim=0)[token]))
                    history.append(token)
                row.append(fsum(values))
            rows.append(row)
        return Scores.measured(rows)
