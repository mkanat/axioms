"""Freeze continuations and source records before any answers are scored."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from itertools import takewhile
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.parallel.articles import placements, positions
from ai.training.parallel.articles.adapt import contributors, local, second
from ai.training.parallel.articles.gaps import attempts
from ai.training.parallel.articles.history.run import panels
from ai.training.parallel.articles.origins import END, LIMIT, OUT
from ai.training.parallel.articles.propose import alone, slots

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.adapt import Move
    from ai.training.parallel.articles.gaps import Seed
    from ai.training.parallel.articles.history.run import Panel

type Answers = dict[str, tuple[str, ...]]


def folded(words: Row) -> Row:
    """Use the same alphabet as the public article position tables."""
    return tuple(w.casefold() for w in words)


def check(answer: Row) -> None:
    """Stop immediately upon End, otherwise use all available positions."""
    if (
        not (1 <= len(answer) <= LIMIT)
        or END in answer[:-1]
        or (len(answer) < LIMIT and answer[-1] != END)
    ):
        raise ValueError("Malformed continuation")


class Forecast(NamedTuple):
    """Hold the row IDs, alignment lengths and continuations together."""

    row: int
    cut: int
    donor: int
    suffix: int
    contributors: int
    selected_contributors: int
    changed: int
    answers: Answers

    @classmethod
    def read(cls, line: str) -> Forecast:
        """Reject duplicate or invalid continuations at read time."""
        r, u, d, s, k, j, n, answers = json.loads(line)
        fields = {name: tuple(words) for name, words in answers.items()}
        for value in fields.values():
            check(value)
        return cls(r, u, d, s, k, j, n, fields)


def forecasts(split: str) -> Iterator[Forecast]:
    """Read a previously committed set of predictions."""
    with (OUT / f"{split}.predictions").open(encoding="utf-8") as source:
        for line in source:
            yield Forecast.read(line)


def leading(s: Seed) -> int:
    """Count common consecutive positions backwards from the cut."""
    pairs = zip(reversed(s.q.old), reversed(s.q.start), strict=False)
    return sum(takewhile(bool, (x == y for x, y in pairs)))


def controls(s: Seed, panel: Panel) -> Answers:
    """Use identical visible evidence across all within-prompt comparisons."""
    result = alone(s.q, slots(s.q))
    for name in ("single", "literal", "transfer", "count", "agreement"):
        result[name] = panel.answers[name]
    if s.answer != result["reuse"] or s.answer != panel.answers["origin"]:
        raise ValueError("Original proposal mismatch")
    return result


class Evidence(NamedTuple):
    """All outside observations used for local placement, including provenance."""

    local: positions.Cells
    other: placements.Table
    train: Articles

    def predict(
        self, seeds: tuple[Seed, Seed], panel: Panel
    ) -> tuple[Forecast, dict[str, Move]]:
        """Generate all projections without reading a hidden completion."""
        base, chosen = seeds
        q = base.q
        if (
            q.key() != (panel.row, panel.cut)
            or chosen.q.previous != panel.source
            or chosen.answer != panel.answers["agreement"]
        ):
            raise ValueError("Choice of donor does not match independent replay")
        results = controls(base, panel)
        results.update(local(base, self.local))
        updates, changes = second(chosen, self.other, self.train)
        results.update(updates)
        if base == chosen:
            simple = updates
        else:
            simple, _ = second(base, self.other, self.train)
        results["origin_two"] = simple["two"]
        forecast = Forecast(
            panel.row,
            panel.cut,
            panel.source,
            leading(chosen),
            contributors(base),
            contributors(chosen),
            len(changes),
            results,
        )
        return forecast, changes


def generate(split: str) -> Iterable[tuple[Forecast, dict[str, Move]]]:
    """Keep the two training tables independent of every held-out page."""
    outside = Evidence(
        positions.read(OUT / f"{split}.external"),
        placements.read(OUT / f"{split}.gaps"),
        Articles("train"),
    )
    for seeds, panel in zip(attempts(split), panels(split), strict=True):
        yield outside.predict(seeds, panel)


def write(split: str) -> None:
    """Write all models together with separate records of any secondary changes."""
    total = Counter()
    with (
        (OUT / f"{split}.predictions").open("w", encoding="utf-8") as main,
        (OUT / f"{split}.evidence").open("w", encoding="utf-8") as evidence,
    ):
        for result, changes in generate(split):
            main.write(
                json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n"
            )
            record = (result.row, result.cut, changes)
            evidence.write(
                json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"
            )
            total.update(changes.keys())
    print(split, sum(1 for _ in forecasts(split)), total)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    write(cli.parse_args().split)
