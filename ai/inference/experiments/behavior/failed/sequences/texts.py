"""Fixed examples and the short sentences used for the deletion test."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

FOX = "the quick brown fox"
PAPER = (
    "One of the most interesting things about this system is that we can know when "
    "we don't know something, and also know what data would be required to find out."
)
EXAMPLES = {
    "fox": (FOX, 1, 1),
    "reversed": ("the brown quick fox", 1, 1),
    "pairs": (FOX + " jumped", 2, 2),
    "three-pairs": ("then " + FOX + " jumped", 2, 2),
    "sentence": (FOX + " jumped over the lazy dog", 2, 2),
    "paper": (PAPER, 2, 2),
}


PART_ONE = (
    "Alice's personality is equally similar to Bob's and Carol's.",
    "Can these two statements both be true simultaneously?",
    "Well, let's say that Alice is sort of mild mannered.",
    "Bob and Carol are equally different from her, somehow.",
    "Let's go back to Alice, Bob, and Carol.",
    "This time all we care about is their sense of humor.",
    "Let's say Bob loves dry humor.",
    "She starts laughing when the guy falls out of his chair.",
    "Well, maybe Alice likes her humor even drier than Bob does.",
    "Alice just wonders if he's okay.",
    "So Alice and Bob are the most like each other.",
    "What if we change just one thing?",
    "Let's see how we can use this rule to make an inference.",
)

PART_TWO = (
    "What happens when you have more than three Entities?",
    "These numbers keep getting smaller and smaller.",
    "So things get a lot more complex with four Entities.",
    "It takes at least five such connections to connect all six differences.",
    "Here's an example table that demonstrates this.",
    "We can guarantee completion with nine additional questions.",
    "That's a particularly interesting result for AI.",
    "Transitivity gives us every remaining answer.",
    "We can then repeat that for every other Entity.",
    "The math here is actually quite simple.",
    "You can read that paper to see the full algorithms.",
    "The lower bound is our existing Law of Minimum Decisions.",
    "Then we would need three answers.",
    "If no such chain exists, then the answer is Necessary.",
)

TRIALS = (FOX, FOX + " jumped", *PART_ONE, *PART_TWO)


def sentences(path: Path) -> tuple[str, ...]:
    """Select short prose sentences without equations, lists or letter names."""
    selected: dict[str, None] = {}
    for paragraph in path.read_text(encoding="utf-8").split("\n\n"):
        if not paragraph or not paragraph[0].isupper():
            continue
        for text in re.split(r"(?<=[.?!]) ", paragraph.replace("\n", " ").strip()):
            if (
                6 <= len(text.split()) <= 12
                and re.fullmatch(r"[A-Z][A-Za-z, '\-]+[?.!]", text)
                and not re.search(r"\b[A-Z]\b", text)
            ):
                selected[text] = None
    return tuple(selected)
