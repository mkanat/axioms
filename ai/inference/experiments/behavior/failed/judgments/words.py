"""Fixed before querying the models. Each word follows a space in the prompt."""

from __future__ import annotations

WORDS: tuple[str, ...] = (
    "cat",
    "dog",
    "human",
    "apple",
    "orange",
    "banana",
    "car",
    "bus",
    "train",
    "chair",
    "desk",
    "bed",
    "sun",
    "moon",
    "star",
)
FRESH = (
    "horse",
    "mouse",
    "bear",
    "bread",
    "rice",
    "cheese",
    "boat",
    "ship",
    "plane",
    "shirt",
    "hat",
    "coat",
    "rain",
    "snow",
    "wind",
)

type Question = tuple[str, str, str]


def questions(a: str, b: str, c: str) -> tuple[Question, Question, Question]:
    """Give each concept its turn as anchor, keeping alternatives in catalog order."""
    return (a, b, c), (b, a, c), (c, a, b)
