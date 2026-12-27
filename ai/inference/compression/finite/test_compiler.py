"""Exhaustive checks and negative controls for finite input compression."""

# Standard-library unittest.
# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

from itertools import product
from typing import TYPE_CHECKING, override
from unittest import TestCase

import torch
from ai.inference.compression.finite.compiler import (
    Domain,
    FactTable,
    Projected,
    ScorerTable,
    compile_model,
    load,
    save,
    state_bytes,
    verify,
)
from ai.inference.neural import experiment
from ai.inference.transformer.comparisons import Comparisons
from torch import nn

if TYPE_CHECKING:
    from torch import Tensor


class _WrongShape(nn.Module):
    """Return four values across four calls, but never one per request."""

    def __init__(self):
        super().__init__()
        self.weight = nn.Parameter(torch.zeros(1000))

    @override
    def forward(self, facts: Tensor) -> Tensor:
        return self.weight[:2] if int(facts[(0, 0, 0)]) == 0 else self.weight[:0]


class FiniteTests(TestCase):
    """Protect the declared input contract, complete coverage and exactness."""

    @override
    def setUp(self) -> None:
        """Keep tests deterministic without affecting callers."""
        self.addCleanup(torch.set_num_threads, torch.get_num_threads())
        self.addCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        torch.default_generator.manual_seed(32)

    def test_scorer(self) -> None:
        """Preserve paired pooling and detect a one-bit change in a table row."""
        model = experiment.network().eval()
        compact = load(compile_model(model))
        if not isinstance(compact, ScorerTable):
            self.fail("Wrong format")
        rows = torch.tensor(list(product((-1.0, 0.0, 1.0), repeat=2)))
        pairs = rows.long().view(9, 1, 2)
        result = experiment.counts(pairs)[0] @ model(rows).flatten()
        self.assertTrue(
            torch.equal(result.view(torch.int32), compact(pairs).view(torch.int32))
        )
        compact.scores.view(torch.int32)[0] ^= 1
        with self.assertRaisesRegex(ValueError, "differs bitwise"):
            verify(model, compact)
        with self.assertRaises(ValueError):
            compact(pairs * 2)
        with self.assertRaises(ValueError):
            compact(pairs.float())

    def test_order(self) -> None:
        """Generate all facts independently of the compiler, including duplicates."""
        domain = Domain(2, 2)
        sides = [
            [(x, y) for other in (2, 3) for x, y in ((target, other), (other, target))]
            for target in (0, 1)
        ]
        expected = torch.tensor(list(product(sides[0], sides[0], sides[1], sides[1])))
        self.assertTrue(torch.equal(expected, domain.cases()))
        scores = torch.arange(domain.size, dtype=torch.float32)
        table = FactTable.build(domain, scores)
        self.assertEqual(table.pairs, ())
        actual = torch.cat([table(row[None]) for row in expected])
        self.assertTrue(torch.equal(actual, scores))

    def test_exchangeable(self) -> None:
        """Fold both pairs, then distinguish signed zero on a single reversed pair."""
        domain = Domain(2, 2)
        inputs = domain.cases()
        scores = (
            inputs[:, 0].sum(1) * inputs[:, 1].sum(1)
            + inputs[:, 2].sum(1) * inputs[:, 3].sum(1)
        ).float()
        model = FactTable.build(domain, scores)
        self.assertEqual(model.pairs, (0, 2))
        self.assertEqual(model.scores.numel(), 100)
        self.assertTrue(
            torch.equal(torch.cat([model(r[None]) for r in inputs]), scores)
        )
        scores.zero_()
        scores[16] = -0.0
        self.assertEqual(FactTable.build(domain, scores).pairs, (2,))

    def test_transformer(self) -> None:
        """Reload both artifact types and reject unsupported positions or batching."""
        model = Comparisons()
        model.names = nn.Embedding(4, 16)
        model.eval().requires_grad_(requires_grad=False)
        domain = Domain(2, 1)
        table = load(compile_model(model, domain))
        self.assertLess(state_bytes(table), state_bytes(model))
        self.assertLess(len(save(table)), len(save(model)))
        for case in (
            torch.tensor([[[0, 2], [0, 3]]]),
            torch.tensor([[[0, 5], [1, 3]]]),
            torch.tensor([[[0, 2], [1, 1]]]),
            domain.cases()[:2],
            domain.cases()[:1, :1],
        ):
            with self.assertRaises(ValueError):
                table(case)
        # Construct a kernel-independent positive control for a short sequence.
        for parameter in model.blocks[0].parameters():
            parameter.zero_()
        projected = load(compile_model(model, domain, project=True))
        if not isinstance(projected, Projected):
            self.fail("Wrong format")
        verify(model, projected)

    def test_output_contract(self) -> None:
        """Variable lengths can masquerade as correct logits after concatenation."""
        source = _WrongShape().eval()
        domain = Domain(1, 1)
        with self.assertRaisesRegex(ValueError, "for each request"):
            compile_model(source, domain)
        candidate = FactTable.build(domain, torch.zeros(4)).eval()
        with self.assertRaisesRegex(ValueError, "for each request"):
            verify(source, candidate)

    def test_reject(self) -> None:
        """Fail before expensive enumeration for oversized and unprofitable cases."""
        model = Comparisons()
        with self.assertRaisesRegex(ValueError, "evaluation-mode"):
            compile_model(model, Domain(64, 1))
        model.eval()
        with self.assertRaisesRegex(ValueError, "budget"):
            compile_model(model, Domain(64, 2))
        with self.assertRaisesRegex(ValueError, "shrink"):
            compile_model(model, Domain(64, 1), project=True)
        with self.assertRaisesRegex(ValueError, "shrink"):
            compile_model(model, Domain(10, 2), max_cases=160000)
