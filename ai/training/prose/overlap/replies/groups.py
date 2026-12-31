"""Identify published batches of sparse outputs without pooling writer effects."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.prose.overlap.replies.batch import inputs
from ai.training.prose.overlap.replies.exposure import Ledger

if TYPE_CHECKING:
    from pathlib import Path

GROUPS = ("primary", "partners", "support")


def ledgers(base: Path, split: str, batch: str) -> list[Ledger]:
    """Reconstruct the name, file and actual fallback of each ledger in order."""
    if batch == "primary":
        return inputs(base, split)
    if batch == "partners":
        return [
            Ledger(name, base / "partners" / (split + "." + name), "one_column")
            for name in ("replies", "novel", "slot", "exchange", "agreement", "unseen")
        ] + [
            Ledger(name, base / "history" / (split + "." + name), "one_column")
            for name in ("J-rest", "E-rest")
        ]
    if batch == "support":
        return [
            Ledger(
                "support_" + name,
                base / "returns" / "support" / (split + "." + name + ".replies"),
                "one_" + name,
            )
            for name in ("whole", "column")
        ]
    raise ValueError("Unknown ledger group")


def directory(base: Path, split: str, sources: list[Ledger]) -> Path:
    """Use the same ordering for searches and later checks."""
    return base / "overlap" / "replies" / split / "-".join(s.name for s in sources)
