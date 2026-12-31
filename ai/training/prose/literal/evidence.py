"""Inspect one already-scored request, including source revisions and tie counts."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.literal.audit import HORIZON, RECORD, Reply
from ai.training.prose.literal.check_scores import TIES, reply
from ai.training.prose.literal.repeated import OUTPUT, view
from ai.training.prose.prepare import DATA, TRAIN

if TYPE_CHECKING:
    from ai.training.prose.literal.audit import Words


class Counts:
    """Look up an exact training continuation through a rare interior projection."""

    def __init__(self) -> None:
        """Use only the ordinary position, spelling and count tables."""
        self.text = view(TRAIN / "text")
        self.positions = view(TRAIN / "positions")
        self.counts = view(TRAIN / "counts")

    def sites(self, words: Words) -> memoryview[int]:
        """Read one, two or three consecutive positions as an ordered range."""
        token = words[-1]
        lo, hi = self.counts[token : token + 2]
        for d in range(1, len(words)):

            def previous(p: int, offset: int = d) -> int:
                return self.text[p - offset]

            word = words[-1 - d]
            lo = bisect_left(self.positions, word, lo, hi, key=previous)
            hi = bisect_right(self.positions, word, lo, hi, key=previous)
        return self.positions[lo:hi]

    def history(self, p: int, width: int) -> list[int]:
        """Count this reply at all widths from the selected one through one."""
        answer = reply(self.text, p)
        sequence = (self.text[p], *answer)
        n = len(sequence) - int(sequence[-1] == 0)
        candidates = [
            (j, self.sites(sequence[max(0, j - 2) : j + 1]))
            for j in range(min(2, n - 1), n)
        ]
        shift, hits = min(candidates, key=lambda x: len(x[1]))
        bins = [0] * (width + 1)
        for site in hits:
            q = site - shift
            if q < 2 or tuple(self.text[q : q + len(sequence)]) != sequence:
                continue
            w = 1
            while w < width and self.text[p - w] == self.text[q - w]:
                w += 1
            bins[w] += 1
        for w in range(width - 1, 0, -1):
            bins[w] += bins[w + 1]
        return bins[:0:-1]


def passage(corpus: Paragraphs, row: int, cut: int) -> tuple[str, str]:
    """Display the visible tail and the following text, keeping an earlier End."""
    page = corpus.by_row(row)
    words = corpus.text(row).casefold().split()
    if not 0 < cut <= len(words):
        raise ValueError("Invalid visible length")
    citation = f"{page.title} {page.revision_url} row {row} cut {cut}"
    answer = " ".join(([*words[cut:], "[End]"])[:HORIZON])
    return citation, answer


def run(split: str, row: int, cut: int, *, profile: bool) -> None:
    """Explain both votes after writing. This display also reveals the answer."""
    starts = view(DATA / split / "starts")
    if not (0 <= row < len(starts) - 1 and 0 < cut < starts[row + 1] - starts[row]):
        raise ValueError("Unknown row or cut")
    i = starts[row] + cut - row - 3
    ranks = TIES.unpack_from(mapped(OUTPUT / f"{split}.ties"), i * TIES.size)
    training = view(TRAIN / "starts")
    counter = Counts()
    with Paragraphs(split) as target, Paragraphs("train") as corpus:
        label, answer = passage(target, row, cut)
        print("request", i, label)
        print("author", answer)
        visible = target.text(row).casefold().split()[:cut]
        for j, name in enumerate(("one", "three")):
            c = Reply._make(
                RECORD.unpack_from(mapped(OUTPUT / f"{split}.{name}"), i * RECORD.size)
            )
            print(name, c)
            if not c.width:
                continue
            print("matched", " ".join(visible[-c.width :]))
            origins = {
                "whole": c.whole,
                "column": c.column,
                "short whole": ranks[3 * j],
                "short column": ranks[3 * j + 1],
            }
            for key, p in origins.items():
                r = bisect_right(training, p) - 1
                source, after = passage(corpus, r, p - training[r] + 1)
                print(key, after, source)
                if profile and key.endswith("whole"):
                    counts = counter.history(p, c.width)
                    if counts[0] != c.votes:
                        raise ValueError("Disagreement in the complete vote")
                    print("votes from longest through one", *counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("row", type=int)
    parser.add_argument("cut", type=int)
    parser.add_argument("--profile", action="store_true")
    args = parser.parse_args()
    run(args.split, args.row, args.cut, profile=args.profile)
