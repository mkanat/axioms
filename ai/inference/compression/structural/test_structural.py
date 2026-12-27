"""Regression tests for real-arithmetic certificates and their boundaries."""

# Standard library unittest keeps the project independent of pytest.
# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

from fractions import Fraction
from unittest import TestCase

import torch
from ai.inference.compression.structural import (
    Hull,
    LayerNorm,
    MatrixBlock,
    Step,
    analyze_hf,
    binary32,
    omit_key_bias,
    pad_square,
    replay,
    replay_square,
    simplify,
    simplify_square,
)
from ai.inference.compression.structural.square import after_relu, layers
from torch import nn


class BlockTests(TestCase):
    """Exercise accepted and rejected certificates."""

    def test_relu_feedback(self) -> None:
        """Positive multiples cancel and leave a zero-width constant."""
        block = MatrixBlock(
            torch.tensor([[2.0], [1.0], [0.0]]),
            torch.tensor([[1.0, -2.0, 1.0]]),
            "relu",
            torch.tensor([2.0, 1.0, -1.0]),
            torch.tensor([0.5]),
        )
        small, proof = simplify(block)
        self.assertEqual(small.hidden, 0)
        self.assertEqual(len(proof), 3)
        x = torch.arange(-4.0, 6.0).view(-1, 1)
        self.assertTrue(torch.equal(small(x), block(x)))
        self.assertTrue(torch.equal(small(x), replay(block, proof)(x)))
        self.assertFalse(simplify(small)[1])
        for bad in ((Step(0),), (Step(0, 0),), (Step(2), Step(2))):
            with self.assertRaises(ValueError):
                replay(block, bad)

    def test_signed_product(self) -> None:
        """A shared gate and negatively proportional up rows can merge."""
        block = MatrixBlock(
            torch.tensor([[1.0], [1.0]]),
            torch.tensor([[3.0, 1.0]]),
            "silu",
            up=torch.tensor([[1.0], [-2.0]]),
        )
        reduced, _ = simplify(block)
        self.assertEqual(reduced.hidden, 1)
        x = torch.tensor([[1.5], [0.0], [-1.0]])
        torch.testing.assert_close(block(x), reduced(x))
        for other in (
            MatrixBlock(torch.tensor([[1.0], [-1.0]]), block.output, "relu"),
            MatrixBlock(torch.tensor([[1.0], [2.0]]), block.output, "gelu"),
        ):
            self.assertFalse(simplify(other)[1])

    def test_unrepresentable(self) -> None:
        """Even an addition rounded by binary64 must fail the exact merge."""
        for dtype in (torch.float16, torch.bfloat16, torch.float32, torch.float64):
            small = torch.finfo(dtype).eps / 4
            block = MatrixBlock(
                torch.ones(2, 1, dtype=dtype),
                torch.tensor([[1.0, small]], dtype=dtype),
                "relu",
            )
            self.assertFalse(simplify(block)[1])
            with self.assertRaises(ValueError):
                replay(block, (Step(0, 1),))

    def test_subnormal(self) -> None:
        """A tiny coefficient stays live. Reject hosts flushing subnormals."""
        tiny = torch.tensor([[1]], dtype=torch.int32).view(torch.float32)
        block = MatrixBlock(tiny, torch.ones(1, 1), "relu")
        self.assertFalse(simplify(block)[1])
        if torch.set_flush_denormal(True):
            try:
                for operation in (
                    lambda: simplify(block),
                    lambda: replay(block, (Step(0),)),
                    lambda: LayerNorm.from_tensors(tiny[0], tiny[0]),
                    lambda: after_relu(nn.Linear(2, 2)),
                ):
                    with self.assertRaisesRegex(ValueError, "subnormal"):
                        operation()
            finally:
                torch.set_flush_denormal(False)

    def test_domain(self) -> None:
        """A centered bound proves inactivity that unrestricted analysis cannot."""
        block = MatrixBlock(
            torch.tensor([[1.0, 1.0], [1.0, 0.0]]),
            torch.ones(1, 2),
            "relu",
            torch.tensor([0.0, -1.0]),
        )
        self.assertFalse(simplify(block)[1])
        domain = LayerNorm.from_tensors(torch.ones(2), torch.zeros(2))
        reduced, proof = simplify(block, domain)
        self.assertEqual(reduced.hidden, 0)
        with self.assertRaises(ValueError):
            replay(block, proof)
        hull = Hull(((Fraction(1), Fraction(1)),))
        self.assertEqual(simplify(block, hull)[0].hidden, 1)

    def test_invalid(self) -> None:
        """Reject nonfinite tensors and malformed dimensions."""
        for weights in (torch.tensor([[float("inf")]]), torch.ones(2, 2)):
            with self.assertRaises(ValueError):
                simplify(MatrixBlock(weights, torch.ones(1, 1), "silu"))

    def test_layouts(self) -> None:
        """Recognize a transpose, a regular MLP, and a gated MLP."""
        incoming = torch.tensor([[1.0], [0.0]])
        outgoing = torch.ones(1, 2)
        rows = analyze_hf(
            {
                "h.0.mlp.c_fc.weight": incoming.T,
                "h.0.mlp.c_proj.weight": outgoing.T,
                "layer.mlp.dense_h_to_4h.weight": incoming,
                "layer.mlp.dense_4h_to_h.weight": outgoing,
                "a.mlp.gate_proj.weight": incoming,
                "a.mlp.up_proj.weight": incoming,
                "a.mlp.down_proj.weight": outgoing,
            }
        )
        self.assertEqual([r["remaining"] for r in rows], [1, 1, 1])


class SquareTests(TestCase):
    """Domain coverage and repeated simplification."""

    def test_interior_peak(self) -> None:
        """The second preactivation 1/2 - |x| - |y| peaks strictly inside."""
        first = nn.Linear(2, 4, bias=False)
        first.weight = nn.Parameter(
            torch.tensor([[1.0, 0.0], [-1.0, 0.0], [0.0, 1.0], [0.0, -1.0]]),
            requires_grad=False,
        )
        second = MatrixBlock(
            -torch.ones(1, 4), torch.ones(1, 1), "relu", torch.tensor([0.5])
        )
        self.assertFalse(simplify(second, after_relu(first))[1])

    def test_hook(self) -> None:
        """Modifying a layer by hook invalidates the specified equations."""
        model = nn.Sequential(
            nn.Linear(2, 2), nn.ReLU(), nn.Linear(2, 2), nn.ReLU(), nn.Linear(2, 1)
        )
        model[0].register_forward_hook(lambda *_: torch.ones(2))
        with self.assertRaisesRegex(ValueError, "hook"):
            simplify_square(model)

    def test_multiple_passes(self) -> None:
        """Deleting one consumer frees its input on the next pass."""
        first = nn.Linear(2, 2, bias=False)
        second = nn.Linear(2, 2, bias=False)
        last = nn.Linear(2, 1, bias=False)
        with torch.no_grad():
            first.weight.copy_(torch.eye(2))
            second.weight.copy_(torch.diag(torch.tensor([1.0, -1.0])))
            last.weight.fill_(1.0)
        model = nn.Sequential(first, nn.ReLU(), second, nn.ReLU(), last)
        compact, operations = simplify_square(model)
        self.assertEqual([op.layer for op in operations], [2, 0])
        for variant in (
            compact,
            replay_square(model, operations),
            pad_square(compact, operations),
        ):
            self.assertTrue(torch.equal(model(torch.eye(2)), variant(torch.eye(2))))


class AttentionTests(TestCase):
    """Check packed parameter layout and reject unsafe automatic guesses."""

    def test_groups(self) -> None:
        """Retain the rotating prefix of K and every Q and V coordinate."""
        layer = nn.Linear(4, 24)
        with torch.no_grad():
            layer.bias.copy_(torch.arange(24.0) + 1)
        expected = layer.bias.detach().clone().view(2, 3, 4)
        expected[:, 1, 2:] = 0
        self.assertEqual(omit_key_bias(layer, groups=2, rotary=2), 4)
        self.assertTrue(torch.equal(layer.bias, expected.flatten()))
        self.assertEqual(
            layer.state_dict()["parametrizations.bias.original"].numel(), 20
        )

    def test_guards(self) -> None:
        """An extra unshifted key would invalidate the proof."""
        for invalid in (
            nn.MultiheadAttention(4, 1, add_zero_attn=True),
            nn.MultiheadAttention(4, 1, add_bias_kv=True),
            nn.Linear(4, 12),
        ):
            with self.assertRaises(ValueError):
                omit_key_bias(invalid)
        m = nn.MultiheadAttention(4, 1, batch_first=True).eval().double()
        with torch.no_grad():
            m.in_proj_bias.copy_(torch.arange(12.0) / 8)
            x = torch.eye(4, dtype=torch.float64).unsqueeze(0)
            y = m(x, x, x)[0]
            self.assertEqual(omit_key_bias(m), 4)
            torch.testing.assert_close(m(x, x, x)[0], y, rtol=0, atol=1e-14)


class Binary32Tests(TestCase):
    """Check the stronger signed-zero and rounding guarantees on the square."""

    def test_masks(self) -> None:
        """Keep ambiguous near-zero margins and signs of dropped outgoing terms."""
        first = nn.Linear(2, 8)
        second = nn.Linear(8, 8)
        last = nn.Linear(8, 1)
        with torch.no_grad():
            first.weight.zero_()
            first.bias.fill_(-1)
            first.weight[(0, 0)] = 1
            first.bias[0] = -1 - torch.finfo(torch.float32).eps
            second.weight.zero_()
            second.bias.fill_(-1)
            second.bias[0] = 1
            last.weight.fill_(-1)
            last.weight[(0, 0)] = -0.0
            last.bias.fill_(-0.0)
        model = nn.Sequential(first, nn.ReLU(), second, nn.ReLU(), last)
        payload = binary32.pack(model)
        restored = binary32.restore(payload, original=model)
        self.assertTrue(torch.equal(layers(restored)[0].weight[0], first.weight[0]))
        x = torch.eye(2)
        y = binary32.reference(model, x)
        self.assertTrue(y.signbit().all())
        self.assertTrue(
            torch.equal(
                y.view(torch.int32), binary32.reference(restored, x).view(torch.int32)
            )
        )
        for bad in (payload[:-1], payload + b"0", b"junk" + payload[4:]):
            with self.assertRaises(ValueError):
                binary32.restore(bad)
        changed = bytearray(payload)
        changed[-9] ^= 1
        with self.assertRaisesRegex(ValueError, "certificate"):
            binary32.restore(bytes(changed), original=model)
        wrong = binary32.restore(bytes(changed))
        self.assertFalse(binary32.reference(wrong, x).signbit().any())

    def test_rejections(self) -> None:
        """Refuse overflow risks, unsupported inputs and larger payloads."""
        first = nn.Linear(2, 2)
        model = nn.Sequential(
            first, nn.ReLU(), nn.Linear(2, 2), nn.ReLU(), nn.Linear(2, 1)
        )
        with torch.no_grad():
            for p in model.parameters():
                p.fill_(1.0)
            with self.assertRaisesRegex(ValueError, "No reduction"):
                binary32.pack(model)
            with self.assertRaisesRegex(ValueError, "Expected finite"):
                binary32.reference(model, torch.tensor([2.0, 0.0]))
            first.weight.fill_(2.0**126)
            with self.assertRaisesRegex(ValueError, "overflow"):
                binary32.pack(model)
