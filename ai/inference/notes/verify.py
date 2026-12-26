"""Count the valid answer sheets for four Entities by checking all of them.

An answer sheet is valid when no cycle of weak inequalities contains a strict one.
Print the number of questions, the number of answer sheets, and the number of valid
sheets for each answer to the first question.
"""

from __future__ import annotations

from collections import Counter
from itertools import product

from questions import differences, questions

ENTITIES = 4
ANSWERS = (-1, 0, 1)
DIFFERENCE_COUNT = len(differences(ENTITIES))
QUESTIONS = questions(ENTITIES)


def is_valid(sheet: tuple[int, ...]) -> bool:
    """Return whether one answer per question leaves every strict answer acyclic."""
    # Bit j of reach[i] means the answers imply that difference i is at most j.
    reach = [0] * DIFFERENCE_COUNT
    for (i, j), answer in zip(QUESTIONS, sheet, strict=True):
        if answer <= 0:
            reach[i] |= 1 << j
        if answer >= 0:
            reach[j] |= 1 << i
    for middle in range(DIFFERENCE_COUNT):
        for i in range(DIFFERENCE_COUNT):
            if reach[i] >> middle & 1:
                reach[i] |= reach[middle]
    return not any(
        answer and reach[i] >> j & 1 and reach[j] >> i & 1
        for (i, j), answer in zip(QUESTIONS, sheet, strict=True)
    )


def main() -> None:
    """Enumerate every answer sheet."""
    print(len(QUESTIONS), len(ANSWERS) ** len(QUESTIONS))
    sheets = product(ANSWERS, repeat=len(QUESTIONS))
    print(Counter(sheet[0] for sheet in sheets if is_valid(sheet)))


if __name__ == "__main__":
    main()
