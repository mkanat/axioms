"""Treat the entire remainder of an earlier paragraph as the unit to transfer."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.align import intervals, replace
from ai.training.parallel.articles.history.donor import contexts, donors
from ai.training.parallel.articles.origins import END, OUT, aligned

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.forecast import Answers
    from ai.training.parallel.articles.history.donor import Candidate
    from ai.training.parallel.articles.origins import Prompt


def transfer(q: Prompt) -> Row:
    """Apply the same whole-interval rule to the full remainder before End."""
    changes = set(intervals(q.old, q.start, aligned(q.old, q.start)))
    return replace(q.tail, changes)


class Proposal(NamedTuple):
    """Contribute at most once per earlier paragraph for each distinct ending."""

    source: Candidate
    moved: Row

    def terms(self, kind: str) -> tuple[Row, ...]:
        """Restrict the allowed alternatives independently of the visible rank."""
        literal = self.source.prompt.tail
        if kind == "vote_copy":
            return (literal,)
        if kind == "vote_moved" or literal == self.moved:
            return (self.moved,)
        if kind == "vote_both":
            return self.moved, literal
        raise ValueError("Unknown rule")


def decide(options: tuple[Proposal, ...], kind: str) -> Row:
    """Choose one whole ending with the same order of preference as history."""
    total: Counter[Row] = Counter()
    originals: dict[Row, set[Row]] = defaultdict(set)
    for p in options:
        for ending in p.terms(kind):
            total[ending] += 1
            originals[ending].add(p.source.prompt.tail)
    return max(
        ((o.source, x) for o in options for x in o.terms(kind)),
        key=lambda pair: (
            pair[0].suffix,
            total[pair[1]],
            len(originals[pair[1]]),
            pair[0].rank,
        ),
    )[1]


def predict(q: Prompt, earlier: dict[int, Row]) -> Answers:
    """Compare full endings, including immediate End and very long continuations."""
    options = tuple(Proposal(c, transfer(c.prompt)) for c in donors(q, earlier))
    top = max(options, key=lambda p: p.source.suffix)
    outcomes = {
        "origin_copy": q.tail,
        "origin_moved": transfer(q),
        "best_copy": top.source.prompt.tail,
        "best_moved": top.moved,
    }
    for kind in ("vote_copy", "vote_moved", "vote_both"):
        outcomes[kind] = decide(options, kind)
    return {k: (*v, END) for k, v in outcomes.items()}


def write(split: str) -> None:
    """Store complete predictions without accessing their answers."""
    with (OUT / f"{split}.complete").open("w", encoding="utf-8") as f:
        for q, earlier in contexts(split):
            result = (*q.key(), predict(q, earlier))
            f.write(
                json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n"
            )


def complete(split: str) -> Iterator[tuple[tuple[int, int], Answers]]:
    """Reject incomplete records before computing exact whole-ending scores."""
    with (OUT / f"{split}.complete").open(encoding="utf-8") as f:
        for line in f:
            row, cut, predictions = json.loads(line)
            answers = {name: tuple(v) for name, v in predictions.items()}
            if any(not v or v[-1] != END or END in v[:-1] for v in answers.values()):
                raise ValueError("Invalid complete sequence")
            yield (row, cut), answers


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    write(cli.parse_args().split)
