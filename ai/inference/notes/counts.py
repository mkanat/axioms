"""Count four-Entity answer sheets and the questions needed to determine one.

An answer sheet gives one answer to each of the twelve questions. A question such as
BAC asks A to compare B and C. The answer is -1 if A favors B, 0 for a tie and 1 if A
favors C. A set of answer sheets is a bitmask over all the valid ones.

Print the question names and the number of valid sheets. Then, for every way to start
with one, two or three known answers, tally the pairs (best case, guarantee) and show
an example of each. Finally, print these numbers for some specific starting answers.
Each summary is (consistent sheets, best case, guarantee).
"""

from __future__ import annotations

from collections import Counter
from functools import cache
from itertools import combinations, product, starmap
from typing import TYPE_CHECKING

from questions import differences, questions

if TYPE_CHECKING:
    from collections.abc import Iterable

ENTITIES = "ABCD"
ANSWERS = (-1, 0, 1)
MAX_KNOWN = 3
STARTING_QUESTIONS = (
    ["ABC"],
    ["ABC", "ADC"],
    ["ABC", "ADB"],
    ["ABC", "BAC"],
    ["ABC", "ADC", "BAD"],
)

DIFFERENCES = differences(len(ENTITIES))
QUESTIONS = questions(len(ENTITIES))

type Costs = tuple[int, int]
type Example = tuple[list[str], tuple[int, ...], tuple[int, int, int]]


def question_name(first: int, second: int) -> str:
    """Name a question with the answering Entity between its two alternatives."""
    left, right = set(DIFFERENCES[first]), set(DIFFERENCES[second])
    return "".join(
        ENTITIES[entity]
        for part in (left - right, left & right, right - left)
        for entity in part
    )


def valid_sheets() -> list[tuple[int, ...]]:
    """Project every weak ranking of the differences onto the questions."""
    size = len(DIFFERENCES)
    return list(
        {
            tuple((ranks[i] > ranks[j]) - (ranks[i] < ranks[j]) for i, j in QUESTIONS)
            for ranks in product(range(size), repeat=size)
            # Require consecutive ranks so that each weak ranking appears once.
            if max(ranks) + 1 == len(set(ranks))
        }
    )


NAMES = list(starmap(question_name, QUESTIONS))
SHEETS = valid_sheets()
ALL_SHEETS = (1 << len(SHEETS)) - 1
# MATCHING[q][answer] is the set of sheets that give this answer to question q.
MATCHING = [
    {
        answer: sum(1 << i for i, sheet in enumerate(SHEETS) if sheet[q] == answer)
        for answer in ANSWERS
    }
    for q in range(len(QUESTIONS))
]


@cache
def questions_needed(sheets: int) -> Costs:
    """Return the (best case, guarantee) of questions that leave a single sheet."""
    if sheets.bit_count() == 1:
        return 0, 0
    best = guarantee = len(QUESTIONS) + 1
    for matching in MATCHING:
        outcomes = [sheets & matching[answer] for answer in ANSWERS]
        if sheets in outcomes:
            continue  # The answer is already known.
        costs = [questions_needed(outcome) for outcome in outcomes if outcome]
        best = min(best, 1 + min(cost[0] for cost in costs))
        guarantee = min(guarantee, 1 + max(cost[1] for cost in costs))
    return best, guarantee


def summarize(sheets: int) -> tuple[int, int, int]:
    """Return the number of sheets, the best case and the guarantee."""
    return sheets.bit_count(), *questions_needed(sheets)


def consistent_sheets(known: Iterable[tuple[int, int]]) -> int:
    """Return the sheets that agree with every known (question, answer)."""
    sheets = ALL_SHEETS
    for question, answer in known:
        sheets &= MATCHING[question][answer]
    return sheets


def print_tally(known_count: int) -> None:
    """Tally the costs over every consistent set of this many known answers."""
    tally: Counter[Costs] = Counter()
    examples: dict[Costs, Example] = {}
    for asked in combinations(range(len(QUESTIONS)), known_count):
        names = [NAMES[question] for question in asked]
        for answers in product(ANSWERS, repeat=known_count):
            sheets = consistent_sheets(zip(asked, answers, strict=True))
            if sheets:
                costs = questions_needed(sheets)
                tally[costs] += 1
                examples.setdefault(costs, (names, answers, summarize(sheets)))
    print(known_count, tally, examples, questions_needed.cache_info(), flush=True)


def print_starting_points(names: list[str]) -> None:
    """Summarize every combination of a tie or favoring the left alternative."""
    asked = [NAMES.index(name) for name in names]
    for answers in product((0, -1), repeat=len(names)):
        sheets = consistent_sheets(zip(asked, answers, strict=True))
        if sheets:
            print(names, answers, summarize(sheets))


def main() -> None:
    """Print the tallies and the specific starting points."""
    print(NAMES, len(SHEETS))
    for known_count in range(1, MAX_KNOWN + 1):
        print_tally(known_count)
    for names in STARTING_QUESTIONS:
        print_starting_points(names)


if __name__ == "__main__":
    main()
