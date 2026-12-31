"""Exact training draw and common prompt addresses for the scale comparison."""

from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

DENOMINATORS = (4096, 512, 64, 8, 2)
PILOT_DENOMINATORS = (128, 32, 8, 4, 2)
TAGS = ("a4096", "b4096", "a512", "b512", "a64", "b64", "a8", "b8", "a2", "b2", "full")
PARTS = ("", "wide", "dense", "free")


def folder(base: Path) -> Path:
    """Keep all new draws under prose/scale in the pilot or full workspace."""
    return base / "prose" / "scale"


def training(base: Path, tag: str) -> Path:
    """Locate one complete training index. The common endpoint already exists."""
    if tag not in TAGS:
        raise ValueError(f"Unknown training draw {tag}")
    return base if tag == "full" else folder(base) / tag


def sample(base: Path, split: str, part: str = "") -> Path:
    """Locate a ledger of openings. Pass no part name for one per article."""
    if split not in {"dev", "test"} or part not in PARTS:
        raise ValueError((split, part))
    middle = f".{part}" if part else ""
    return folder(base) / f"{split}{middle}.tsv"


def draw(purpose: str, page_id: int, size: int) -> int:
    """Take a fixed draw keyed only by purpose and the source article ID."""
    label = f"scale.prose.{purpose}.{page_id}"
    return int.from_bytes(hashlib.sha256(label.encode("ascii")).digest(), "big") % size


def group(page_id: int, *, pilot: bool) -> int:
    """Give each training article one byte, 0 to 4 for A and 5 to 9 for B."""
    entry = draw("train", page_id, 4096)
    thresholds = PILOT_DENOMINATORS if pilot else DENOMINATORS
    level = next(i for i, d in enumerate(thresholds) if entry % 2048 < 4096 // d)
    return level + (5 if entry >= 2048 else 0)


def included(tag: str, code: int) -> bool:
    """Test an article's membership in a training draw."""
    if tag not in TAGS or not 0 <= code < 10:
        raise ValueError((tag, code))
    if tag == "full":
        return True
    return code // 5 == int(tag[0] == "b") and code % 5 <= DENOMINATORS.index(
        int(tag[1:])
    )
