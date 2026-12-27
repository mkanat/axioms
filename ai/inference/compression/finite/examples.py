"""Obtain frozen models for the finite-domain experiments."""

from __future__ import annotations

from itertools import product
from typing import TYPE_CHECKING
from unittest.mock import patch

import torch
from ai.inference.neural import experiment
from ai.inference.transformer import comparisons

if TYPE_CHECKING:
    from ai.inference.transformer.comparisons import Comparisons
    from torch import nn


def trained_scorer(seed: int) -> nn.Sequential:
    """Capture the paired scorer the original training function normally discards."""
    factory = experiment.network
    models: list[nn.Sequential] = []

    def remember() -> nn.Sequential:
        model = factory()
        models.append(model)
        return model

    with patch.object(experiment, "network", remember):
        reference, _ = experiment.fit(seed)
    paired = models[0]
    paired.eval().requires_grad_(requires_grad=False)
    inputs = torch.tensor(list(product((-1.0, 0.0, 1.0), repeat=2)))
    actual = paired(inputs).flatten()
    if not torch.equal(reference.view(torch.int32), actual.view(torch.int32)):
        raise ValueError("Captured scorer disagrees with experiment.fit")
    return paired


def trained_small(seed: int) -> Comparisons:
    """Use the repository training recipe with four opponents and two facts per side."""
    with patch.multiple(comparisons, VOCABULARY=4, TRAIN_K=2):
        return comparisons.train(seed, mixed=True)
