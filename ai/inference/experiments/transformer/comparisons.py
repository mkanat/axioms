"""Predict a missing comparison from a set of observed winner/loser pairs."""

from __future__ import annotations

from statistics import mean, stdev
from typing import TYPE_CHECKING, override

import torch
from torch import nn

if TYPE_CHECKING:
    from torch import Tensor

VOCABULARY = 64
WIDTH = 32
TRAIN_K = 8
STEPS = 800
BATCH = 128


class Comparisons(nn.Module):
    """Encode raw facts as tokens, with no position or matching features."""

    def __init__(self):
        """Initialize two attention layers and a binary classification head."""
        super().__init__()
        self.names = nn.Embedding(VOCABULARY + 2, WIDTH // 2)
        self.blocks = nn.Sequential(
            *(
                nn.TransformerEncoderLayer(
                    WIDTH, 4, 64, dropout=0, batch_first=True, norm_first=True
                )
                for _ in range(2)
            )
        )
        self.head = nn.Linear(WIDTH, 1)

    @override
    def forward(self, facts: Tensor) -> Tensor:
        """Pool all the encoded facts and predict whether B beats C."""
        tokens = self.names(facts).flatten(2)
        result: Tensor = self.head(self.blocks(tokens).mean(1)).flatten()
        return result


def encode(ids: Tensor, wins: Tensor) -> Tensor:
    """Represent the winner first, then the loser. B and C have IDs 0 and 1."""
    targets = torch.arange(2).view(1, 2, 1)
    return torch.stack(
        (torch.where(wins, targets, ids), torch.where(wins, ids, targets)), -1
    ).flatten(1, 2)


def names(size: int, k: int) -> Tensor:
    """Draw 2k distinct anonymous IDs per case."""
    return torch.rand(size, VOCABULARY).argsort()[:, : 2 * k].view(size, 2, k) + 2


def sample(size: int, k: int) -> tuple[Tensor, Tensor, Tensor, Tensor]:
    """Show each target k opponents. Half are common to both targets."""
    ids = names(size, k)
    private = ids.clone()
    ids[:, 1, : k // 2] = ids[:, 0, : k // 2]
    scores = torch.rand(size, VOCABULARY + 2, dtype=torch.float64)
    opponent = scores.gather(1, ids.flatten(1)).view(size, 2, k)
    wins = scores[:, :2, None] > opponent
    return ids, wins, private, scores[:, 0] > scores[:, 1]


def train(seed: int, *, mixed: bool) -> Comparisons:
    """Train from scratch on fresh rankings, then freeze."""
    torch.default_generator.manual_seed(seed)
    model = Comparisons()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.002)
    loss = nn.BCEWithLogitsLoss()
    for _ in range(STEPS):
        ids, wins, _, target = sample(BATCH // 2 if mixed else BATCH, TRAIN_K)
        facts = encode(ids, wins)
        if mixed:
            count = BATCH // 4
            positive, negative = matched(count, TRAIN_K)
            facts = torch.cat((facts, positive, negative))
            target = torch.cat((target, torch.ones(count), torch.zeros(count)))
        logits = model(facts)
        optimizer.zero_grad()
        loss(logits, target.float()).backward()
        optimizer.step()  # pyrefly: ignore[partially-unknown-type]
    return model.eval().requires_grad_(requires_grad=False)


def matched(size: int, k: int) -> tuple[Tensor, Tensor]:
    """Return paired worlds with identical win counts but opposite proofs."""
    ids = names(size, k)
    shared = k // 2
    ids[:, 1, :shared] = ids[:, 0, :shared]
    # B and C both beat half their opponents. Only the first shared
    # opponent lies between them. A private result compensates for it.
    wins = torch.zeros_like(ids, dtype=torch.bool)
    # Vary the number of other shared wins, offset by private losses.
    threshold = torch.randint(shared, (size, 1, 1))
    wins[:, :, 1:shared] = torch.arange(shared - 1) < threshold
    wins[:, :, shared + 1 :] = ~wins[:, :, 1:shared]
    wins[:, 0, 0] = True
    wins[:, 1, shared] = True
    return encode(ids, wins), encode(ids, wins.flip(1))


@torch.inference_mode()
def evaluate(model: Comparisons, k: int, seed: int) -> list[float]:
    """Use the same test worlds for both training procedures within each seed."""
    torch.default_generator.manual_seed(1000 + seed * 100 + k)
    results = []
    for _ in range(20):
        ids, wins, private, target = sample(256, k)
        predicted = model(encode(ids, wins)) > 0
        renamed = model(encode(private, wins)) > 0
        positive, negative = matched(128, k)
        paired = torch.cat((model(positive) > 0, model(negative) < 0))
        difference = wins[:, 0].sum(1) - wins[:, 1].sum(1)
        counting = ((difference > 0) == target).float()
        counting[difference == 0] = 0.5
        forced = (wins[:, 0, : k // 2] != wins[:, 1, : k // 2]).any(1)
        results.append(
            torch.stack(
                (forced, counting, predicted == target, renamed == target, paired)
            )
        )
    return [float(value) for value in torch.cat(results, 1).mean(1) * 100]


def main() -> None:
    """Print percentages and standard deviations across independent fits."""
    torch.set_num_threads(3)
    print("training,k,forced,counting,original,renamed,balanced")
    for mixed in (False, True):
        rows: dict[int, list[list[float]]] = {k: [] for k in (2, 4, 8, 16, 32)}
        for seed in range(11, 16):
            model = train(seed, mixed=mixed)
            for k, values in rows.items():
                values.append(evaluate(model, k, seed))
        for k, values in rows.items():
            print(
                "mixed" if mixed else "ordinary",
                k,
                *(
                    f"{mean(column):.2f} ± {stdev(column):.2f}"
                    for column in zip(*values, strict=True)
                ),
                sep=",",
                flush=True,
            )


if __name__ == "__main__":
    main()
