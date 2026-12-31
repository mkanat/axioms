"""Check transfer evidence and witnesses at sampled cuts using the position tables."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.prose.joint.gap.check.bounds import PACKED
from ai.training.prose.joint.gap.check.replay import PILOT, affordable
from ai.training.prose.joint.gap.check.sample import (
    FIRST,
    STRIDE,
    Inputs,
    Sparse,
    table,
)

from .proof import PROOF, Survey
from .replay import EXCHANGE, check
from .votes import MODES, RECORD, propose

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ai.training.prose.joint.gap.check.replay import Words
    from ai.training.prose.joint.gap.check.sample import Source


class Mapped:
    """Read source article IDs, training positions and replies by numeric address."""

    def __init__(self, path: Path, source: Source) -> None:
        """Use the common training position index for larger samples."""
        self.starts = table(path / "links" / "index" / "starts")
        self.pages = table(path / "prose" / "train" / "pages")
        self.source = source
        if len(self.starts) != len(self.pages) + 1:
            raise ValueError("Inconsistent training pages")

    @property
    def text(self) -> Sequence[int]:
        """Read individual IDs in physical training order."""
        return self.source.text

    def hits(self, key: Words) -> Sequence[int]:
        """Return all physical positions for the given short ending."""
        return self.source.occurrences(key)

    def reply(self, p: int) -> Words:
        """Recover up to six positions from the chosen origin."""
        return self.source.reply(p)

    def page(self, address: int) -> int:
        """Recover the article number of the containing training paragraph."""
        return self.pages[bisect_right(self.starts, address) - 1]


def draws(data: Sparse, limit: int) -> set[int]:
    """Take the middle record in each equal-sized segment of the file."""
    n = min(data.count, limit)
    return {
        data.data[((2 * j + 1) * data.count // (2 * n)) * data.width] for j in range(n)
    }


class Outputs:
    """Store the three related files for a single vote convention."""

    def __init__(self, directory: Path, mode: str) -> None:
        """Require all three file formats and collect comparison counts."""
        self.evidence = Sparse(directory / mode, RECORD.size)
        self.replies = Sparse(directory / (mode + ".replies"), PACKED.size)
        self.proofs = Sparse(directory / (mode + ".proof"), PROOF.size)
        self.tally: Counter[str] = Counter()

    def sample(self) -> set[int]:
        """Supplement the unconditional sample with offers and accepted transfers."""
        return draws(self.evidence, 1024) | draws(self.replies, 2048)

    def lookup(self, i: int) -> tuple[bytes, bytes, bytes]:
        """Expose only the three stored records for this request."""
        return self.evidence.lookup(i), self.replies.lookup(i), self.proofs.lookup(i)


def sample(name: str) -> None:
    """Recompute every pilot opening or a development sample in request order."""
    data = Inputs(name, [])
    path = PILOT if name == "pilot" else PILOT.parent.parent
    source = Mapped(path, data.source)
    survey = Survey(source)
    outputs = [Outputs(EXCHANGE / name, mode) for mode in MODES]
    if name == "pilot":
        selected = set(range(len(data.lower)))
    else:
        selected = set(range(FIRST, len(data.lower), STRIDE))
        for output in outputs:
            selected.update(output.sample())
    for i in sorted(selected):
        data.source.cache.clear()
        q = data.prefix(i)
        one = data.literal(i)
        data.source.check_width(q, one.length, one.whole)
        lower, _ = affordable(data.source, q, one.length)
        if lower != data.lower[i]:
            raise ValueError(f"Wrong search minimum at {i}")
        sites = data.source.align(q, lower)
        candidates = propose(source, i, q, sites)
        for output, expected in zip(outputs, candidates, strict=True):
            check(survey, output.tally, expected, output.lookup(i))
    print("cuts", len(selected))
    for mode, output in zip(MODES, outputs, strict=True):
        print(mode, *sorted(output.tally.items()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev"))
    sample(parser.parse_args().dataset)
