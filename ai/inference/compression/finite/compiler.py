"""Compile frozen scorers on explicitly bounded inputs and verify every output bit."""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from itertools import product
from math import prod
from typing import TYPE_CHECKING, override

import torch
from ai.inference.neural import experiment
from ai.inference.transformer.comparisons import WIDTH, Comparisons
from torch import nn

if TYPE_CHECKING:
    from torch import Tensor


def state_bytes(model: nn.Module) -> int:
    """Count all weights and persistent buffers, including unmodified layers."""
    return sum(t.nbytes for t in model.state_dict().values())


def _frozen(model: nn.Module) -> None:
    if any(layer.training for layer in model.modules()):
        raise ValueError("Use an evaluation-mode scorer")
    if any(
        t.device.type != "cpu" or t.dtype != torch.float32
        for t in model.state_dict().values()
    ):
        raise ValueError("Use CPU float32 weights")
    if torch.is_autocast_enabled("cpu"):
        raise ValueError("Disable autocasting")


def _scores(model: nn.Module) -> Tensor:
    inputs = torch.tensor(
        list(product((-1.0, 0.0, 1.0), repeat=2)), dtype=torch.float32
    )
    scores: Tensor = model(inputs).flatten()
    if (
        scores.shape != (9,)
        or scores.dtype != torch.float32
        or not torch.isfinite(scores).all()
    ):
        raise ValueError("Expected nine finite float32 scores")
    return scores


class ScorerTable(nn.Module):
    """Keep the paired scorer's nine outputs and its original pooling rule."""

    def __init__(self, scores: Tensor):
        """Store an independent copy of all nine rows."""
        super().__init__()
        self.scores = nn.Parameter(scores.detach().clone(), requires_grad=False)

    @override
    def forward(self, pairs: Tensor) -> Tensor:
        """Predict from a batch of ternary intermediary rows."""
        if (
            pairs.device.type != "cpu"
            or pairs.dtype != torch.int64
            or pairs.ndim != 3
            or pairs.shape[2] != 2
            or ((pairs < -1) | (pairs > 1)).any()
        ):
            raise ValueError("Expected int64 signs of shape [batch, rows, 2]")
        hist, _ = experiment.counts(pairs)
        return hist @ self.scores


@dataclass(frozen=True)
class Domain:
    """A singleton sequence with k facts for each target, B first and then C."""

    opponents: int
    k: int

    def __post_init__(self) -> None:
        """Reject empty or unindexable domains before constructing any tensors."""
        if (
            not 1 <= self.opponents < 2**62
            or not 1 <= self.k <= 31
            or self.size >= 2**63
        ):
            raise ValueError("Invalid or unindexable domain")

    @property
    def size(self) -> int:
        """Each position has two directions per opponent."""
        return int((2 * self.opponents) ** (2 * self.k))

    def neighbors(self) -> tuple[int, ...]:
        """First positions of disjoint adjacent pairs within each target's facts."""
        return tuple(
            pos + offset for pos in (0, self.k) for offset in range(0, self.k - 1, 2)
        )

    def entries(self, pairs: tuple[int, ...]) -> int:
        """Store an unordered pair in a single triangular block."""
        if pairs != tuple(i for i in self.neighbors() if i in pairs):
            raise ValueError("Invalid paired positions")
        base = 2 * self.opponents
        return prod(
            [base] * (2 * self.k - 2 * len(pairs))
            + [base * (base + 1) // 2] * len(pairs)
        )

    def cases(self) -> Tensor:
        """Enumerate singleton inputs in lexicographic order."""
        code = torch.arange(self.size)[:, None]
        places = (2 * self.opponents) ** torch.arange(2 * self.k - 1, -1, -1)
        digits = (code // places) % (2 * self.opponents)
        other = 2 + digits // 2
        target = torch.arange(2).repeat_interleave(self.k)
        first = (digits % 2) == 0
        return torch.stack(
            (torch.where(first, target, other), torch.where(first, other, target)),
            dim=-1,
        )

    def encode(self, facts: Tensor) -> Tensor:
        """Return per-position radix digits, rejecting unsupported sequences."""
        if (
            facts.dtype != torch.int64
            or facts.device.type != "cpu"
            or facts.shape != (1, 2 * self.k, 2)
        ):
            raise ValueError("Expected one CPU int64 sequence of the declared length")
        target = torch.arange(2).repeat_interleave(self.k)
        left, right = facts[0].unbind(-1)
        second = right == target
        other = torch.where(second, left, right)
        if not (
            ((left == target) | second) & (other >= 2) & (other < 2 + self.opponents)
        ).all():
            raise ValueError("Invalid target, opponent or token order")
        return 2 * (other - 2) + second


class FactTable(nn.Module):
    """Store logits in radix order, folding only proven interchangeable positions."""

    def __init__(self, domain: Domain, scores: Tensor, pairs: tuple[int, ...]):
        """Store the canonical subset of singleton outputs."""
        super().__init__()
        if scores.shape != (domain.entries(pairs),):
            raise ValueError("Wrong table length")
        self.domain = domain
        self.pairs = pairs
        self.scores = nn.Parameter(scores.detach().clone(), requires_grad=False)

    @classmethod
    def build(cls, domain: Domain, scores: Tensor) -> FactTable:
        """Test each disjoint swap on all sequences and keep its upper triangle if exact."""
        base = 2 * domain.opponents
        grid = scores.view(torch.int32).view([base] * (2 * domain.k))
        pairs = tuple(
            i for i in domain.neighbors() if torch.equal(grid, grid.transpose(i, i + 1))
        )
        for i in reversed(pairs):
            rows, cols = torch.triu_indices(base, base)
            block = scores.view(base**i, base, base, -1)
            scores = block[:, rows, cols, :].reshape(-1)
        return cls(domain, scores, pairs)

    @override
    def forward(self, facts: Tensor) -> Tensor:
        """Look up the canonical sequence using mixed-radix indexing."""
        digits = self.domain.encode(facts)
        base = 2 * self.domain.opponents
        index = 0
        i = 0
        while i < len(digits):
            if i in self.pairs:
                a, b = sorted((int(digits[i]), int(digits[i + 1])))
                rank = a * (2 * base - a - 1) // 2 + b
                index = index * (base * (base + 1) // 2) + rank
                i += 2
            else:
                index = index * base + int(digits[i])
                i += 1
        return self.scores[index : index + 1].clone()


class Projected(nn.Module):
    """Tabulate normalized Q/K/V projections while retaining both attention layers."""

    def __init__(self, source: Comparisons, domain: Domain):
        """Replace first-layer normalization and input projection with token lookup."""
        super().__init__()
        self.domain = domain
        first = source.blocks[0]
        if not isinstance(first, nn.TransformerEncoderLayer):
            raise TypeError("Expected the first block to be a Transformer encoder")
        attn = first.self_attn
        if attn.in_proj_bias is None or attn.in_proj_weight is None:
            raise ValueError("Expected packed Q/K/V projection with bias")
        self.names = source.names
        self.out = attn.out_proj
        self.rest = nn.Sequential(first.norm2, first.linear1, nn.ReLU(), first.linear2)
        self.second = source.blocks[1]
        self.head = source.head
        alphabet = torch.tensor(
            [
                (other, target) if reverse else (target, other)
                for target, other, reverse in product(
                    range(2), range(2, domain.opponents + 2), range(2)
                )
            ]
        )
        tokens = first.norm1(self.names(alphabet).flatten(1))
        values = (tokens @ attn.in_proj_weight.T + attn.in_proj_bias).view(
            -1, 3, 4, WIDTH // 4
        )
        values[:, 0] *= (WIDTH // 4) ** -0.5
        self.projections = nn.Parameter(values, requires_grad=False)

    @override
    def forward(self, facts: Tensor) -> Tensor:
        """Apply the reduced first layer and the original downstream operations."""
        digits = self.domain.encode(facts)
        digits[self.domain.k :] += 2 * self.domain.opponents
        query, key, value = (
            self.projections[digits].permute(1, 2, 0, 3).contiguous().unbind()
        )
        weights = torch.softmax(torch.bmm(query, key.transpose(1, 2)), dim=-1)
        attended = torch.bmm(weights, value).transpose(0, 1).reshape(1, -1, WIDTH)
        x = self.names(facts).flatten(2) + self.out(attended)
        y = self.second(x + self.rest(x))
        result: Tensor = self.head(y.mean(1)).flatten()
        return result


type Compact = ScorerTable | FactTable | Projected


def save(model: nn.Module) -> bytes:
    """Use the same torch.save container for original and reduced state."""
    buffer = BytesIO()
    contract: tuple[int, ...] = ()
    if isinstance(model, FactTable | Projected):
        contract = (model.domain.opponents, model.domain.k)
    if isinstance(model, FactTable):
        contract += model.pairs
    torch.save((type(model).__name__, contract, model.state_dict()), buffer)
    return buffer.getvalue()


def load(blob: bytes) -> Compact:
    """Restore a local artifact without requiring its original weights."""
    name, contract, state = torch.load(
        BytesIO(blob), map_location="cpu", weights_only=True
    )
    model: Compact
    if name == "ScorerTable":
        model = ScorerTable(torch.empty(9))
    elif name == "FactTable":
        domain = Domain(*contract[:2])
        model = FactTable(domain, state["scores"], contract[2:])
    elif name == "Projected":
        domain = Domain(*contract)
        if state["projections"].shape != (4 * domain.opponents, 3, 4, WIDTH // 4):
            raise ValueError("Wrong projection length")
        with torch.device("meta"):
            empty = Comparisons()
            empty.names = nn.Embedding(domain.opponents + 2, WIDTH // 2)
            model = Projected(empty, domain)
    else:
        raise ValueError("Unknown compact format")
    model.load_state_dict(state, assign=True)
    model.eval().requires_grad_(requires_grad=False)
    return model


def _singleton_scores(model: nn.Module, cases: Tensor) -> Tensor:
    """Validate and copy each output before the next call may reuse its storage."""
    logits = torch.empty(len(cases), dtype=torch.float32, device="cpu")
    for i, case in enumerate(cases):
        result = model(case[None].clone())
        if (
            not isinstance(result, torch.Tensor)
            or result.shape != (1,)
            or result.dtype != torch.float32
            or result.device.type != "cpu"
        ):
            raise ValueError(
                "Expected a CPU float32 tensor of shape (1,) for each request"
            )
        logits[i] = result[0]
    return logits


@torch.inference_mode()
def verify(source: nn.Module, model: Compact) -> None:
    """Check every supported input in the exact CPU invocation shape."""
    _frozen(source)
    _frozen(model)
    if isinstance(model, ScorerTable):
        original, candidate = _scores(source), model.scores
    else:
        cases = model.domain.cases()
        original = _singleton_scores(source, cases)
        candidate = _singleton_scores(model, cases)
    if original.dtype != torch.float32 or not torch.isfinite(original).all():
        raise ValueError("Invalid reference logits")
    if not torch.equal(original.view(torch.int32), candidate.view(torch.int32)):
        raise ValueError("At least one output differs bitwise")


@torch.inference_mode()
def compile_model(
    source: nn.Module,
    domain: Domain | None = None,
    *,
    project: bool = False,
    max_cases: int = 65536,
) -> bytes:
    """Require deterministic functions of values and shape, independent of storage.

    Return a verified artifact only when both state and serialized size shrink.
    """
    _frozen(source)
    reduced: Compact
    if domain is None:
        if project:
            raise ValueError("Projection requires a Transformer domain")
        reduced = ScorerTable(_scores(source))
    else:
        if domain.size > max_cases:
            raise ValueError("Domain exceeds exhaustive verification budget")
        if project:
            if (
                not isinstance(source, Comparisons)
                or source.names.num_embeddings != domain.opponents + 2
            ):
                raise ValueError("Expected matching comparison Transformer")
            reduced = Projected(source, domain)
        else:
            if 4 * domain.entries(domain.neighbors()) >= state_bytes(source):
                raise ValueError("Logit table would not shrink the model")
            logits = _singleton_scores(source, domain.cases())
            reduced = FactTable.build(domain, logits)
    blob = save(reduced)
    if state_bytes(reduced) >= state_bytes(source) or len(blob) >= len(save(source)):
        raise ValueError("Replacement would not shrink the model")
    verify(source, load(blob))
    return blob
