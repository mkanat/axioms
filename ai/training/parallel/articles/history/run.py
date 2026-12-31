"""Predict complete continuations and preserve the available choices before scoring."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.articles.history.donor import candidate, contexts, donors
from ai.training.parallel.articles.history.select import (
    Ballot,
    alternatives,
    ballots,
    decide,
)
from ai.training.parallel.articles.origins import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.history.donor import Candidate
    from ai.training.parallel.articles.origins import Prompt

FOLDER = OUT / "history"


class Panel(NamedTuple):
    """Store information about the proposed endings without any target."""

    row: int
    cut: int
    sources: tuple[int, ...]
    source: int
    support: int
    distinct: int
    available: tuple[Row, ...]
    eligible: tuple[Row, ...]
    answers: dict[str, Row]

    def show(self) -> str:
        """Return the selected words with their paragraph and cut numbers."""
        return f"{self.row}\t{self.cut}\t{' '.join(self.answers['agreement'])}\n"

    @classmethod
    def restore(cls, line: str) -> Panel:
        """Read the complete evidence record for one opening."""
        row, cut, sources, source, support, distinct, available, eligible, answers = (
            json.loads(line)
        )
        return cls(
            row,
            cut,
            tuple(sources),
            source,
            support,
            distinct,
            tuple(map(tuple, available)),
            tuple(map(tuple, eligible)),
            {k: tuple(v) for k, v in answers.items()},
        )


def misalign(options: tuple[Candidate, ...]) -> tuple[Ballot, ...]:
    """Keep each original tail, but take the changes from the next prior prefix."""
    ordered = sorted(options, key=lambda o: o.prompt.previous)
    return tuple(
        Ballot(a, alternatives(a.prompt._replace(old=b.prompt.old)))
        for a, b in zip(ordered, [*ordered[1:], ordered[0]], strict=True)
    )


def raw(rows: tuple[Ballot, ...], *, capped: bool = False) -> Row:
    """Ignore how many different original endings contributed to the count."""
    votes = Counter(t for r in rows for t in r.choices)
    return max(
        ((r.source, t) for r in rows for t in r.choices),
        key=lambda pair: (
            pair[0].suffix,
            min(2, votes[pair[1]]) if capped else votes[pair[1]],
            pair[0].rank,
        ),
    )[1]


def predict(q: Prompt, earlier: dict[int, Row]) -> Panel:
    """Use the same candidate pool for all unrestricted donor comparisons."""
    options = donors(q, earlier)
    if q.previous not in {o.prompt.previous for o in options}:
        raise ValueError("Missing original donor")
    rows = ballots(options)
    source, proposal = decide(rows)
    agreeing = [r.source for r in rows if proposal in r.choices]
    available = tuple(dict.fromkeys(t for r in rows for t in r.choices))
    eligible = tuple(
        dict.fromkeys(
            t for r in rows if r.source.suffix == source.suffix for t in r.choices
        )
    )
    single = max(options, key=lambda o: o.suffix)
    strict = candidate(q)
    both = tuple(Ballot(c, tuple(dict.fromkeys((c.reuse, c.copy)))) for c in options)
    transfer = tuple(Ballot(c, (c.reuse,)) for c in options)
    literal = tuple(Ballot(c, (c.copy,)) for c in options)
    answers = {
        "origin": strict.reuse,
        "ordered": options[0].reuse,
        "single": single.reuse,
        "copy": single.copy,
        "literal": decide(literal)[1],
        "transfer": decide(transfer)[1],
        "both": decide(both)[1],
        "count": raw(rows),
        "twice": raw(rows, capped=True),
        "rotate": decide(misalign(options))[1],
        "agreement": proposal,
    }
    return Panel(
        q.row,
        len(q.start),
        tuple(c.prompt.previous for c in options),
        source.prompt.previous,
        len(agreeing),
        len({o.copy for o in agreeing}),
        available,
        eligible,
        answers,
    )


def write(split: str) -> None:
    """Keep a separate file of the main predictions for combined evaluations."""
    FOLDER.mkdir(exist_ok=True, parents=True)
    multiple = 0
    total = 0
    with (
        (FOLDER / f"{split}.tsv").open("w", encoding="utf-8") as summary,
        (FOLDER / f"{split}.panels").open("w", encoding="utf-8") as details,
    ):
        for q, earlier in contexts(split):
            panel = predict(q, earlier)
            details.write(
                json.dumps(panel, ensure_ascii=False, separators=(",", ":")) + "\n"
            )
            summary.write(panel.show())
            total += 1
            multiple += len(panel.sources) > 1
    print(split, "openings", total, "with alternatives from multiple rows", multiple)


def panels(split: str) -> Iterator[Panel]:
    """Require the summary and all its underlying evidence to agree."""
    with (
        (FOLDER / f"{split}.tsv").open(encoding="utf-8") as summary,
        (FOLDER / f"{split}.panels").open(encoding="utf-8") as details,
    ):
        for line, record in zip(summary, details, strict=True):
            panel = Panel.restore(record)
            if panel.show() != line:
                raise ValueError("Prediction mismatch")
            yield panel


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    write(cli.parse_args().split)
