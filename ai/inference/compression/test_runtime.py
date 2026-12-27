"""Exercise streaming and structural inspection on tiny local Transformers."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

import shutil
from collections.abc import Sized
from importlib import import_module
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, override
from unittest import TestCase, skipUnless

import torch
from ai.inference.compression.analyze import analyze
from ai.inference.compression.archive import Archive, pack
from ai.inference.compression.runtime import reference, stream

if TYPE_CHECKING:
    from torch import Tensor, nn


@skipUnless(
    find_spec("transformers") and find_spec("safetensors"), "Optional local models"
)
class StreamingTests(TestCase):
    """Keep the dense model and the directory visible to the adapter separate."""

    @override
    def setUp(self) -> None:
        self.addCleanup(torch.set_num_threads, torch.get_num_threads())
        self.addCleanup(
            torch.default_generator.set_state, torch.default_generator.get_state()
        )
        torch.set_num_threads(1)
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)

    def _save(self, kind: str, *, tied: bool) -> tuple[Path, Path, Path]:
        api = import_module("transformers")
        if kind == "gpt2":
            cfg = api.GPT2Config(
                n_embd=16,
                n_head=2,
                n_layer=1,
                n_inner=32,
                n_positions=32,
                vocab_size=32,
                tie_word_embeddings=tied,
            )
        else:
            cls = api.LlamaConfig if kind == "llama" else api.GPTNeoXConfig
            cfg = cls(
                hidden_size=16,
                num_attention_heads=2,
                num_hidden_layers=1,
                intermediate_size=32,
                max_position_embeddings=32,
                vocab_size=32,
                tie_word_embeddings=tied,
            )
        dense = self.root / (kind + str(tied))
        local = self.root / (dense.name + "_local")
        local.mkdir()
        torch.default_generator.manual_seed(43)
        model = api.AutoModelForCausalLM.from_config(cfg)
        model.save_pretrained(dense, safe_serialization=True)
        shutil.copyfile(dense / "config.json", local / "config.json")
        path = local / "archived.axwt"
        pack(dense / "model.safetensors", path)
        return dense, local, path

    @staticmethod
    @torch.inference_mode()
    def _logits(model: nn.Module) -> Tensor:
        ids = torch.tensor([[3, 5, 1], [7, 11, 4]])
        out = model(ids, use_cache=True)
        step = model(ids[:, :1], past_key_values=out.past_key_values, use_cache=True)
        return torch.cat((out.logits, step.logits), dim=1).view(torch.uint8)

    def test_models(self) -> None:
        """Check all adapters, weight tying, logit bits, cache updates and cleanup."""
        for kind, tied in (
            ("gpt2", True),
            ("llama", True),
            ("gpt_neox", False),
            ("gpt_neox", True),
        ):
            with self.subTest(architecture=kind, tied=tied):
                dense, local, path = self._save(kind, tied=tied)
                result = analyze(
                    dense / "model.safetensors", structural=True, detail=True
                )
                self.assertIn("real_arithmetic_only", result)
                layers = result["layers"]
                self.assertTrue(isinstance(layers, Sized) and len(layers) == 1)
                expected = self._logits(reference(dense, torch.float32))
                with path.open("rb") as file:
                    model = stream(local, Archive(file))
                    self.assertTrue(torch.equal(expected, self._logits(model)))
                    self.assertTrue(all(p.is_meta for p in model.parameters()))
                    with self.assertRaisesRegex(RuntimeError, "inference_mode"):
                        model(torch.tensor([[1, 2]]))
                    with torch.inference_mode(), self.assertRaises(IndexError):
                        model(torch.tensor([[33]]))
                    self.assertTrue(all(p.is_meta for p in model.parameters()))

    def test_incompatible(self) -> None:
        """Reject incompatible configs and damaged data before first use."""
        _, gpt, path = self._save("gpt2", tied=True)
        _, llama, _ = self._save("llama", tied=False)
        with path.open("rb") as file, self.assertRaisesRegex(ValueError, "embedding"):
            stream(llama, Archive(file))
        broken = bytearray(path.read_bytes())
        broken[-1] ^= 1
        path.write_bytes(broken)
        with path.open("rb") as file, self.assertRaisesRegex(ValueError, "digest"):
            stream(gpt, Archive(file))

    def test_nonstandard_activation(self) -> None:
        """A zero preactivation may yield a nonzero output under another activation."""
        dense, _, _ = self._save("gpt2", tied=True)
        (dense / "config.json").write_text(
            '{"model_type":"gpt2","activation_function":"sigmoid"}',
            encoding="utf-8",
        )
        source = dense / "model.safetensors"
        with self.assertRaisesRegex(ValueError, "Unsupported activation_function"):
            analyze(source, structural=True)
        self.assertIn("matrices", analyze(source))
