"""Score saved continuations against separate labels, retaining every subject."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.paragraph_facts.baseball.prepare import OUTPUTS
from ai.training.paragraph_facts.score import references
from ai.training.paragraph_facts.transfer.discover import PANEL
from ai.training.paragraph_facts.transfer.extend import TARGET
from ai.training.paragraph_facts.transfer.generate import PANELS, panel, predictions

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.paragraph_facts.transfer.generate import Record

type Pair = tuple[str, str]
type Metrics = Counter[str]
VALUES = [
    "offered",
    "earlier",
    "later",
    "paired",
    "years",
    "year_pair",
    "complete",
    "four",
    "repeats",
    "different",
    "same",
    "other",
    "changed",
    "won",
    "lost",
    "pair_up",
    "pair_down",
    "four_up",
    "four_down",
]


class Facts(NamedTuple):
    """The same projection of an answer record and a generated continuation."""

    place: Pair
    years: Pair

    @classmethod
    def proposed(cls, rec: Record, method: str) -> Facts:
        """Take each answer with original casing ignored."""
        a, b = rec.pair
        return cls(
            (a.name(method).casefold(), b.name(method).casefold()),
            (a.year(method), b.year(method)),
        )

    @property
    def complete(self) -> bool:
        """Require all four slots, with no skip over a missing slot."""
        return all(self.place) and all(self.years)


def keys(kind: str) -> dict[str, Facts]:
    """Keep all four independent answers exclusively for scoring."""
    if kind == "title":
        return {k: Facts(x.city, x.when) for k, x in references(kind).items()}
    raw = (PANEL / "answers.tsv").read_bytes()
    if hashlib.sha256(raw).hexdigest() != OUTPUTS["answers.tsv"]:
        raise ValueError("Unexpected scoring key")
    result = {}
    for line in raw.decode().splitlines():
        k, a, b, x, y, _, _ = line.split("\t")
        entry = Facts((tokenize(x).casefold(), tokenize(y).casefold()), (a, b))
        if k in result or not entry.complete:
            raise ValueError("Duplicate or missing entry")
        result[k] = entry
    if result.keys() != panel(kind).keys():
        raise ValueError("Subjects differ across files")
    return result


def paired(kind: str) -> Iterator[tuple[Record, Facts]]:
    """Read one subject at a time to avoid accumulating all the provenance."""
    records = keys(kind)
    for r in predictions(kind):
        yield r, records[r.code]


def note(totals: Metrics, key: Facts, proposed: Facts, main: Facts) -> None:
    """Record exact single, paired and joint recovery and paired changes."""
    right = key.place == proposed.place
    distinct = key.place[0] != key.place[1]
    both = key.place == main.place
    totals["paired"] += right
    totals["different"] += right and distinct
    totals["same"] += right and not distinct
    totals["repeats"] += all(proposed.place) and proposed.place[0] == proposed.place[1]
    totals["year_pair"] += key.years == proposed.years
    totals["complete"] += proposed.complete
    totals["four"] += proposed == key
    totals["pair_up"] += both and not right
    totals["pair_down"] += right and not both
    totals["four_up"] += main == key and proposed != key
    totals["four_down"] += main != key and proposed == key
    for i, label in enumerate(("earlier", "later")):
        word = proposed.place[i]
        reference = key.place[i]
        totals["offered"] += bool(word)
        totals["years"] += proposed.years[i] == key.years[i]
        totals[label] += word == reference
        totals["other"] += distinct and word == key.place[1 - i]
        totals["changed"] += main.place[i] != word
        totals["won"] += main.place[i] == reference and word != reference
        totals["lost"] += word == reference and main.place[i] != reference


def summary(kind: str) -> None:
    """Count primary and secondary outcomes with fixed subject denominators."""
    totals: dict[str, Metrics] = defaultdict(Counter)
    groups: Counter[str] = Counter()
    methods: set[str] = set()
    for rec, key in paired(kind):
        group = "same" if key.place[0] == key.place[1] else "different"
        groups[group] += 1
        if not rec.page:
            if any(c.choices or c.dates for c in rec.pair):
                raise ValueError("Answers for a missing page")
            continue
        groups[group + "_matched"] += 1
        main = Facts.proposed(rec, TARGET)
        if not methods:
            methods = set(rec.pair[0].choices)
        if any(x.choices.keys() != methods for x in rec.pair):
            raise ValueError("Not every method ran for this title")
        for m in methods:
            answer = Facts.proposed(rec, m)
            if m in rec.written and rec.written[m].complete != answer.complete:
                raise ValueError("Recorded a sentence without four positions")
            note(totals[m], key, answer, main)
    print(kind, dict(groups))
    print("method", *VALUES)
    for name, data in sorted(totals.items()):
        print(name, *(data[k] for k in VALUES))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", choices=PANELS, required=True)
    summary(parser.parse_args().panel)
