"""Test which word, group and next-token answers survive a one-weight deletion."""

from __future__ import annotations

import json
from itertools import combinations
from pathlib import Path
from typing import NamedTuple

from ai.inference.experiments.behavior.failed.sequences.endings import (
    TARGET,
    WORDS,
    observe,
    verify_geometry,
)
from ai.inference.experiments.behavior.failed.sequences.trial import exact, sign


class Query(NamedTuple):
    """First delete context words, then ask the anchor to choose between groups."""

    removed: int
    x: int
    y: int
    z: int

    def difference(self, scores: dict[int, int]) -> int:
        """Return the difference of the two interactions in this context."""
        m, x, y, z = self
        return scores[m | x | y] - scores[m | y] - scores[m | x | z] + scores[m | z]

    def individual(self) -> bool:
        """All three participants are individual occurrences."""
        return self.x.bit_count() == self.y.bit_count() == self.z.bit_count() == 1

    def balanced(self) -> bool:
        """Check for alternatives of equal size."""
        return self.y.bit_count() == self.z.bit_count()


QUESTIONS = tuple(
    Query(m, x, y, z)
    for m in range(32)
    for x in range(1, 32)
    for y, z in combinations(range(1, 32), 2)
    if not (m & (x | y | z) or x & (y | z) or y & z)
)
PHRASE = Query(0, *TARGET)


def ordering(scores: dict[int, int]) -> tuple[int, ...]:
    """Rank the individual interactions separately in every retained sentence."""
    order = []
    for m in range(32):
        words = [i for i in WORDS if not i & m]
        if len(words) < 3:
            continue
        values = [
            scores[m | i | j] - scores[m | i] - scores[m | j]
            for i, j in combinations(words, 2)
        ]
        order.extend(sign(a - b) for a, b in combinations(values, 2))
    return tuple(order)


def continuations(scores: dict[int, int]) -> dict[tuple[int, int, int], int]:
    """Compare two later tokens after every subsequence of the preceding words."""
    # If the first alternative is bit i then 0 through i-1 selects every prefix.
    # The probability of the common prefix cancels in each log odds difference.
    return {
        (i, j, p): scores[31 ^ p ^ i] - scores[31 ^ p ^ j]
        for i, j in combinations(WORDS, 2)
        for p in range(i)
    }


NEXT = (8, 16, 1)


class Answers(NamedTuple):
    """Keep only ternary answers and the highest-scoring token on a copy prompt."""

    choices: tuple[int, ...]
    orders: tuple[int, ...]
    direct: dict[tuple[int, int, int], int]
    gap_orders: tuple[int, ...]
    copy: tuple[int, ...]

    @property
    def prior(self) -> tuple[int, ...]:
        """The order of the five words with no preceding words."""
        return tuple(v for (_, _, p), v in self.direct.items() if p == 0)

    @property
    def next_word(self) -> int:
        """Compare fox with the ending after the first word."""
        return self.direct[NEXT]

    def changes(self, other: Answers) -> set[Query]:
        """Find every group query whose answer differs."""
        return {
            q
            for q, a, b in zip(QUESTIONS, self.choices, other.choices, strict=True)
            if a != b
        }


def answers(row: dict[int, float], winners: tuple[int, ...]) -> Answers:
    """Also compare the two final words as continuations of the first."""
    if row.keys() != set(range(31)):
        raise ValueError("Expected all 31 nonempty subsequences")
    scores = exact({str(k): v for k, v in row.items()})
    gaps = continuations(scores)
    return Answers(
        tuple(sign(q.difference(scores)) for q in QUESTIONS),
        ordering(scores),
        {k: sign(v) for k, v in gaps.items()},
        tuple(
            sign(gaps[(i, j, a)] - gaps[(i, j, b)])
            for i, j in combinations(WORDS, 2)
            for a, b in combinations(range(i), 2)
        ),
        winners,
    )


CASES = {"gentleman": (21205, (0, 173)), "tells": (8599, (176,))}


class Observation(NamedTuple):
    """Log probabilities of subsequences, then direct next-token measurements."""

    scores: dict[int, float]
    winners: tuple[int, ...]
    gap: float
    probability: float

    def sheet(self) -> Answers:
        """Only the winners and the comparisons reach the audit."""
        return answers(self.scores, self.winners)


def details(word: str, name: str, obs: Observation, before: Observation) -> None:
    """Print the distinct effects on phrase and next-token questions."""
    base, new = before.sheet(), obs.sheet()
    changes = base.changes(new)
    scores = obs.scores
    prior = scores[23] - scores[15]
    after = scores[22] - scores[14]
    margin = scores[7] - scores[1] - scores[14] + scores[8]
    print(
        word,
        name,
        "changed",
        len(changes),
        "individual",
        sum(q.individual() for q in changes),
        "equal sizes",
        sum(q.balanced() for q in changes),
        "ordering changes",
        sum(a != b for a, b in zip(base.orders, new.orders, strict=True)),
        "priors unchanged",
        base.prior == new.prior,
        "direct changes",
        [k for k, v in base.direct.items() if v != new.direct[k]],
        "gap orders unchanged",
        base.gap_orders == new.gap_orders,
    )
    print("Phrase gap", margin, "fox vs ending before and after the", prior, after)
    print(
        "Copy winners, logit gap and probability",
        obs.winners,
        obs.gap,
        obs.probability,
        flush=True,
    )


def verify(word: str, i: int, original: Observation, result: Observation) -> None:
    """Check selected examples at the two main precisions."""
    base, edited = original.sheet(), result.sheet()
    if base.orders != edited.orders or base.prior != edited.prior:
        raise AssertionError("Individual ordering changed")
    if base.gap_orders != edited.gap_orders:
        raise AssertionError("The order of next-token margins changed")
    expected = {NEXT} if word == "gentleman" else set()
    if {k for k, v in base.direct.items() if v != edited.direct[k]} != expected:
        raise AssertionError("A different next-token judgment changed")
    different = base.changes(edited)
    if word == "gentleman":
        if base.next_word != -1 or edited.next_word != 1:
            raise AssertionError("Expected fox to overtake gentleman")
        if i == 0:
            if {q for q in different if q.balanced()} != {PHRASE}:
                raise AssertionError("Expected only the phrase among equal sizes")
            verify_geometry(
                "pythia",
                *(
                    observe(exact({str(k): v for k, v in obs.scores.items()}))
                    for obs in (result, original)
                ),
            )
        elif different:
            raise AssertionError("Expected every group judgment to survive")
    elif different != {PHRASE}:
        raise AssertionError("Expected only the phrase to change")
    if base.copy != (CASES[word][0],) or edited.copy != (
        (13,) if word == "gentleman" else (310,)
    ):
        raise AssertionError("The selected copy prompt no longer reproduces")


def replay(path: Path) -> None:
    """Check all the original and edited results from saved model measurements."""
    recorded = json.loads(path.read_text(encoding="utf-8"))
    for word, (_, selected) in CASES.items():
        records = {
            i: Observation(
                {int(k): v for k, v in obs["scores"].items()},
                tuple(obs["winners"]),
                obs["gap"],
                obs["probability"],
            )
            for i, obs in recorded[word].items()
        }
        base = records["original"]
        details(word, "original", base, base)
        for index in selected:
            edited = records[str(index)]
            verify(word, index, base, edited)
            details(word, str(index), edited, base)


if __name__ == "__main__":
    replay(Path(__file__).with_name("effects.json"))
