"""Ask another writer for one position just inside, at or beyond joint support."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.live.write import Draft, Step
from ai.training.prose.opening.interior.live.rollout.follow import LIMIT, Route
from ai.training.prose.opening.interior.live.rollout.step import COMPARE, generate

if TYPE_CHECKING:
    from ai.training.prose.live.names import Words
    from ai.training.prose.opening.interior.live.reader import Interior

OFFSETS = {"early": -1, "at": 0, "late": 1}
WRITERS = ("opening_col", "fresh", "stay", "one_col")
METHODS = {
    f"{when}_{writer}": (shift, writer)
    for when, shift in OFFSETS.items()
    for writer in WRITERS
}
MAIN = "at_opening_col"


class Score(NamedTuple):
    """Number correct before the first error, plus the position of the one change."""

    hits: int
    position: int


class Experiment:
    """Compute exact counts by visiting only the matched part of the path."""

    def __init__(self, route: Route, rule: str) -> None:
        """Read a partially supported alignment and keep the other visits reusable."""
        self.route = route
        self.rule = rule
        self.x = route.at(0).options[rule]
        if rule not in COMPARE or not 1 <= self.x.k <= 5:
            raise ValueError("Need a partial agreement")
        self.tail: dict[int, int] = {}

    def resume(self, j: int) -> int:
        """Continue with the same remaining policy when all prior words matched."""
        if j == len(self.route.expected):
            return j
        if j not in self.tail:
            branch = Route(self.route.at, j, self.route.expected[j:])
            self.tail[j] = j + branch.follow(self.rule, "block").hits
        return self.tail[j]

    def choose(self, j: int, writer: str) -> Score:
        """Intervene only when all originally committed positions matched."""
        expected = self.route.expected
        position = j + 1
        for i in range(j):
            if self.x.words[i] != expected[i]:
                return Score(i, position)
            if not expected[i]:
                return Score(i + 1, position)
        if writer == "stay" and j < 6:
            word = self.x.words[j]
        else:
            rule = self.rule if writer in {"stay", "fresh"} else writer
            next_words = self.route.at(j).options[rule].words
            if not next_words:
                return Score(j, position)
            word = next_words[0]
        if expected[j] != word:
            return Score(j, position)
        return Score(self.resume(j + 1), position)

    def scores(self) -> dict[str, Score]:
        """Compare the same schedules to the two earlier fixed policies."""
        result = {
            name: self.choose(self.x.k + delta, writer)
            for name, (delta, writer) in METHODS.items()
        }
        for mode in ("6", "block"):
            result[mode] = Score(self.route.follow(self.rule, mode).hits, self.x.k + 1)
        return result


def draft(reader: Interior, prompt: Words, rule: str, method: str) -> Draft:
    """Write the actual draft and resume on its generated prefix even after errors."""
    initial = reader.inspect(prompt)
    old, k = reader.choose(initial, rule)
    if rule not in COMPARE or not 1 <= k <= 5:
        raise ValueError("Need a partial agreement")
    if method in {"6", "block"}:
        return generate(reader, prompt, rule, method, LIMIT)
    offset, who = METHODS[method]
    n = k + offset
    use_old = who == "stay" and n < 6
    part = old.reply[: n + int(use_old)]
    steps = [Step(initial, old, part)] if part else []
    if part and not part[-1]:
        return Draft(part[:-1], "End", steps)
    if not use_old:
        choose = reader.inspect(prompt + part)
        choice = reader.decide(choose, rule if who in {"stay", "fresh"} else who)
        one = choice.reply[:1]
        steps.append(Step(choose, choice, one))
        if not one:
            return Draft(part, "abstain", steps)
        if not one[0]:
            return Draft(part, "End", steps)
        part += one
    tail = generate(reader, prompt + part, rule, "block", LIMIT - len(part))
    return Draft(part + tail.words, tail.stop, [*steps, *tail.steps])
