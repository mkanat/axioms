"""Compare the single-witness rule with the independently written column rule."""

from __future__ import annotations

import argparse
from collections import Counter

from ai.training.allpairs.continuing.run import decode

from .run import DEST, HOME, PROSE, ids, openings
from .score import trim


def compare(split: str) -> Counter[str]:
    """Verify every supported decision at the original cut across both programs."""
    source = ids(PROSE / "combined" / f"{split}.prior")
    observations = ids(PROSE / "literal" / f"{split}.one")
    counts: Counter[str] = Counter()
    with (DEST / split / "replies").open(encoding="utf-8") as stream:
        replies = (
            decode(line) for line in stream if line.split(maxsplit=2)[1] == "literal"
        )
        for i, (row, r) in enumerate(zip(openings(split), replies, strict=True)):
            width = observations[row.request * 8]
            start = row.request * 19 + 6
            expected = trim(source[start : start + 6])
            if r.number != i or width != len(r.masks[0]):
                raise ValueError("Different literal suffix widths")
            if not expected:
                if width or r.masks[0]:
                    raise ValueError("Evidence for an abstention")
                counts["fallback"] += 1
            elif expected[0] != r.tokens[0]:
                raise ValueError("Column winner disagrees with literal next")
            else:
                counts["identical"] += 1
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    answers = compare(args.split)
    (HOME / f"{args.split}-audit.txt").write_text(
        "".join(f"{k} {v}\n" for k, v in sorted(answers.items())), encoding="utf-8"
    )
