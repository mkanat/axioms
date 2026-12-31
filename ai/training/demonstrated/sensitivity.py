"""Post hoc check of the preference for copying a previously observed crossing."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.demonstrated.alignment import load
from ai.training.demonstrated.motion import demonstrated, english, unlinked
from ai.training.demonstrated.transfer import (
    Inventory,
    actions,
    controls,
    questions,
    score,
    subsets,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.demonstrated.alignment import Text
    from ai.training.demonstrated.motion import Move
    from ai.training.demonstrated.transfer import Action, Panel


def comparisons(book: Inventory, move: Move) -> Iterator[tuple[str, tuple[int, ...]]]:
    """Remove only the first priority, leaving the candidate set untouched."""
    if move.mass not in book.contacts:
        return
    # These comparisons in the original study never used the separate
    # adjacency count. Changing it has no effect on any key below.
    keys = dict(book.rules(move, 0))
    if "copy" in keys:
        yield "exact", (1,)
    yield "fixed", keys["origins"]
    for label in ("origins", "frame", "inside", "reverse_origins"):
        yield label, keys[label][1:]
    # The remaining two tie criteria count witnesses and distinct crossings.
    # What happens if a tie is settled just by the enumeration order?
    yield "agreement", keys["origins"][1:2]
    yield "frame_agreement", keys["frame"][1:2]


def predict(book: Inventory, row: Text) -> dict[str, Action]:
    """Use only the source words to choose each crossing."""
    best: dict[str, tuple[int, ...]] = {}
    winners: dict[str, Action] = {}
    for candidate in actions(row):
        for label, preference in comparisons(book, candidate.move):
            if preference > best.get(label, ()):
                best[label] = preference
                winners[label] = candidate
    return winners


def evaluate(panel: Panel, tag: str, linked: set[Move], text: set[Move]) -> None:
    """Measure the opportunity to copy and score on identical references."""
    largest = Counter(m.mass for m in sorted(linked)).most_common(3)
    tests = subsets(panel, text, {mass for mass, _ in largest})
    sources = {"text": text, "linked": linked, **dict(controls(linked, text))}
    for source, observations in sources.items():
        inv = Inventory(observations)
        outputs = {
            i: predict(inv, panel.corpus.rows[i].text) for i in panel.alternatives
        }
        available = {i for i, pred in outputs.items() if "exact" in pred}
        new = tests["new"]
        if source == "text":
            tests["new_no_copy"] = new - available
        print("copy", tag, source, len(new), len(new & available), flush=True)
        screens = {**tests, "offers_copy": new & available}
        for cohort, ids in screens.items():
            if not ids:
                continue
            if source.startswith("draw") and cohort != "new":
                continue
            for rule in (
                "fixed",
                "origins",
                "frame",
                "inside",
                "reverse_origins",
                "agreement",
                "frame_agreement",
            ):
                result = score(panel, ids, outputs, rule)
                if rule == "fixed" and cohort == "offers_copy" and result.right:
                    raise ValueError(
                        "A new reference should not be reachable by exact copying"
                    )
                print(
                    "score",
                    tag,
                    source,
                    cohort,
                    rule,
                    len(ids),
                    result.right,
                    result.types,
                    f"{result.groups:.2f}",
                )


def main() -> None:
    """Preserve the same screens and ask how often the priority mattered."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["dev", "test"])
    args = parser.parse_args()
    corpus = load("train")
    positions = english(exclude=False)
    linked = demonstrated(corpus, corpus.direct)
    text = unlinked(positions, exclude=False, build=False)
    held = load(args.panel)
    for key, references in (("D", held.direct), ("I", held.indirect)):
        evaluate(questions(held, references), key, linked, text)


if __name__ == "__main__":
    main()
