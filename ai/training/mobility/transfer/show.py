"""Look up reciprocal substitutions without downloading the training corpus."""

from __future__ import annotations

import argparse
from itertools import combinations

from .learned.place import choices

EXAMPLE = "The shocked lady looked uncomfortable ."


def substitutions(
    words: list[str], indices: list[int], millions: int
) -> tuple[list[str], list[str]]:
    """Apply exactly the requested independent changes and show their evidence."""
    fixed = choices(millions)
    output = words.copy()
    notes = []
    for i in indices:
        if i < 0 or i >= len(words):
            raise ValueError(f"No token at index {i}")
        a = words[i]
        if a not in fixed:
            notes.append(f"{i}  {a}  no qualifying partner")
            continue
        p = fixed[a]
        output[i] = p.b
        notes.append(
            f"{i}  {a} → {p.b}  {p.common}/{p.union} shared frames in the union"
        )
    return output, notes


def variants(original: list[str], changed: list[str]) -> list[str]:
    """Render every subset of up to three changes, including the original."""
    edits = [
        i for i, (x, y) in enumerate(zip(original, changed, strict=True)) if x != y
    ]
    if len(edits) > 3:
        raise ValueError("Choose at most three indices with --at for --subsets")
    texts = []
    for k in range(len(edits) + 1):
        for subset in combinations(edits, k):
            texts.append(
                " ".join(
                    y if i in subset else original[i] for i, y in enumerate(changed)
                )
            )
    return texts


def main() -> None:
    """Preserve case and the supplied token boundaries in a short prompt."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "text",
        nargs="?",
        default=EXAMPLE,
        help="quoted space-delimited tokens, including punctuation",
    )
    parser.add_argument("--millions", type=int, choices=(1, 10, 100), default=100)
    parser.add_argument(
        "--at",
        type=int,
        nargs="+",
        help="zero-based positions, by default all mapped words",
    )
    parser.add_argument(
        "--subsets",
        action="store_true",
        help="show the original and each subset of up to three edits",
    )
    args = parser.parse_args()
    words = args.text.split()
    fixed = choices(args.millions)
    indices = args.at or [i for i, a in enumerate(words) if a in fixed]
    try:
        changed, notes = substitutions(words, indices, args.millions)
        texts = variants(words, changed) if args.subsets else [" ".join(changed)]
    except ValueError as exc:
        parser.error(str(exc))
    print("\n".join(notes or ["No qualifying partners"]))
    print("\n".join(texts))


if __name__ == "__main__":
    main()
