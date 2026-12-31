"""Let several aligned rows support the same proposed ending."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.articles.propose import alone, slots

if TYPE_CHECKING:
    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.history.donor import Candidate
    from ai.training.parallel.articles.origins import Prompt

type Answer = tuple[Candidate, Row]


class Ballot(NamedTuple):
    """Give a row one vote per distinct proposal, preserving preference order."""

    source: Candidate
    choices: tuple[Row, ...]


def alternatives(prompt: Prompt) -> tuple[Row, ...]:
    """Test whole-interval transfer, literal copy, then both edge alignments."""
    proposals = alone(prompt, slots(prompt))
    return tuple(
        dict.fromkeys(proposals[k] for k in ("reuse", "copy", "left", "right"))
    )


def ballots(candidates: tuple[Candidate, ...]) -> tuple[Ballot, ...]:
    """Keep each row's original ending alongside all its proposed versions."""
    return tuple(Ballot(c, alternatives(c.prompt)) for c in candidates)


def decide(rows: tuple[Ballot, ...]) -> Answer:
    """Prefer longer suffix, then repeated support, then distinct old endings."""
    support: Counter[Row] = Counter()
    original: dict[Row, set[Row]] = defaultdict(set)
    for ballot in rows:
        for y in ballot.choices:
            support[y] += 1
            original[y].add(ballot.source.copy)

    return max(
        ((r.source, y) for r in rows for y in r.choices),
        key=lambda item: (
            item[0].suffix,
            support[item[1]],
            len(original[item[1]]),
            item[0].rank,
        ),
    )


def best(candidates: tuple[Candidate, ...]) -> Answer:
    """Return the donor of the winning proposal and the proposed continuation."""
    return decide(ballots(candidates))
