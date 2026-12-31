"""Stream matched paragraphs in original 2023 order. No link labels are opened."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.revisions.prepare import DEST, SPLITS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


class Pair(NamedTuple):
    """Rows are zero-based within their snapshot and partition."""

    page: int
    revision: int
    old_row: int
    new_row: int
    old: str
    new: str

    @property
    def revision_url(self) -> str:
        """Locate the precise later Wikipedia revision supplied with the release."""
        return f"https://en.wikipedia.org/w/index.php?oldid={self.revision}"


def pairs(
    split: str,
    cohort: str = "leads",
    directory: Path = DEST,
) -> Iterator[Pair]:
    """Choose the first paragraph of each shared page or mutual paragraph matches."""
    if split not in SPLITS or cohort not in {"leads", "pairs"}:
        raise ValueError("Expected a known split and cohort")
    with (directory / f"{split}.{cohort}.tsv").open(encoding="utf-8") as rows:
        for line in rows:
            page, rev, old, new, x, y = line.removesuffix("\n").split("\t")
            yield Pair(int(page), int(rev), int(old), int(new), x, y)
