"""Check conversational novelty again with all standalone punctuation removed."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.answers.dialogue import TEXTS
from ai.training.answers.discover import OUT
from ai.training.answers.displays import unique
from ai.training.completion.index import ROOT, Index

if TYPE_CHECKING:
    from ai.training.answers.discover import Words

RESULTS = OUT / "punctuation.tsv"


class Search:
    """Skip marks, never row boundaries. Check both sides of the rarest word."""

    def __init__(self, index: Index) -> None:
        """Keep one flag per distinct Mass for lookups in the index."""
        self.index = index
        self.retained = bytes(not w or w[0].isalnum() for w in index.words)

    def seen(self, words: Words) -> bool:
        """Check for at least one occurrence, including inside a larger interval."""
        codes = tuple(self.index.encode(words))
        if not codes or min(codes) <= 0:
            return False
        if self.index.contains(codes):
            return True
        i = min(range(len(codes)), key=lambda j: self.index.frequency(codes[j]))
        before, after = codes[:i][::-1], codes[i + 1 :]
        keep = self.retained
        text = self.index.text
        for p in self.index.witnesses([codes[i]], 1):
            left = p
            for code in before:
                left -= 1
                while not keep[text[left]]:
                    left -= 1
                if text[left] != code:
                    break
            else:
                right = p
                for code in after:
                    right += 1
                    while not keep[text[right]]:
                        right += 1
                    if text[right] != code:
                        break
                else:
                    return True
        return False


def stripped(text: str) -> Words:
    """Retain alphabetic or numeric tokens in already tokenized exchanges."""
    return tuple(w for w in text.split() if w[0].isalnum())


def main() -> None:
    """Test all distinct questions admitting a stricter transfer and their answers."""
    searches = [Search(Index(ROOT / corpus / "index")) for corpus in TEXTS]
    with RESULTS.open("w", encoding="utf-8") as stream:
        for corpus in TEXTS:
            rows = [
                c.record for c in unique(corpus) if "trusted" in c.record["choices"]
            ]
            unseen = []
            for row in rows:
                q, a = row["question"], row["choices"]["trusted"]
                fresh = tuple(
                    not any(s.seen(stripped(text)) for s in searches) for text in (q, a)
                )
                print(corpus, row["row"], *map(int, fresh), sep="\t", file=stream)
                unseen.append(fresh)
            print(
                corpus,
                len(rows),
                "new question",
                sum(q for q, _ in unseen),
                "new answer",
                sum(a for _, a in unseen),
                "both",
                sum(q and a for q, a in unseen),
                flush=True,
            )


if __name__ == "__main__":
    main()
