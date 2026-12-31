"""Find an ending anywhere in training allowing one word edit."""

from __future__ import annotations

from array import array
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ai.training.completion.index import Index


def close_copy(table: Index, words: tuple[int, ...]) -> bool:
    """Check one substitution, deletion or insertion, including an exact match."""
    n = len(words)
    if n < 6:
        raise ValueError("Expected at least six words")
    # Leave a hole in the proposed text. The training hole can contain
    # zero or one word. At least one intact triple remains on a fixed side.
    triples = [table.witnesses(words[i : i + 3], 3) for i in range(n - 2)]
    for split in range(n + 1):
        for gap in range(2 if split < n else 1):
            # gap is the number of proposed words skipped at this position.
            intact = [j for j in range(n - 2) if j + 3 <= split or j >= split + gap]
            anchor = min(intact, key=lambda i: len(triples[i]))
            before = array("I", words[:split])
            after = array("I", words[split + gap :])
            for k in range(1 - gap, 2):
                offset = anchor + 2 + (k - gap if anchor >= split else 0)
                for end in triples[anchor]:
                    start = end - offset
                    cut = start + split
                    if start < 2 or cut + k + len(after) > len(table.text):
                        continue
                    if (
                        (not k or table.text[cut])
                        and table.text[start:cut] == before
                        and table.text[cut + k : cut + k + len(after)] == after
                    ):
                        return True
    return False


def original(table: Index, words: tuple[int, ...]) -> bool:
    """Require a longest run of at most three quarters, plus the edit check."""
    length = 3 * len(words) // 4 + 1
    return not any(
        table.contains(words[j : j + length]) for j in range(len(words) - length + 1)
    ) and not close_copy(table, words)
