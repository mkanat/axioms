"""Look for the judged introductions with and without their invented names."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, fields
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.exposure import Seen
from ai.training.descriptions.expand import effects, inputs, panel, readings, seat
from ai.training.descriptions.expand.occupied import score, surfaces

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.descriptions.expand.inputs import Words


class Wording(NamedTuple):
    """Only the body can demonstrate novelty beyond supplying the name."""

    name: Words
    description: Words
    full: Words
    body: Words


def wording(item: panel.Candidate, close: str) -> Wording:
    """Omit the given name and a single final closing token without changing anything else."""
    q = item.request
    if item.text[: len(q.opening)] != q.opening:
        raise ValueError("Unmatched name")
    body = item.text[len(q.opening) :]
    if body and body[-1] == close:
        body = body[:-1]
    return Wording(q.opening, q.description, item.text, body)


def judgments() -> Iterator[tuple[str, readings.Reading]]:
    """Use the sealed readings rather than asking anyone to judge exposure."""
    first = [*panel.proposals("width_modal", "both"), *panel.controls()]
    marks = readings.unpack(
        readings.ARCHIVE.read_text(encoding="utf-8"), first, panel.distribute(first)
    )
    second = list(surfaces.candidates())
    extra = score.unpack(second, score.FILE.read_text(encoding="utf-8"))
    for family, questions, votes in (
        ("first", first, marks),
        ("second", second, extra),
    ):
        for item in questions:
            if item.rule.startswith("check_"):
                continue
            group = family
            if family == "second":
                group = "compact" if item.request.key.endswith("a") else "expanded"
            yield group, readings.Reading(item, *votes[item.code()])


@dataclass(slots=True)
class Tally:
    """Distinguish direct copies, unseen descriptions, and new combinations."""

    n: int = 0
    name_known: int = 0
    description_known: int = 0
    full_known: int = 0
    body_known: int = 0
    supplied: int = 0
    passed: int = 0
    passed_new: int = 0
    passed_join: int = 0
    passed_known_terms: int = 0
    passed_known_description: int = 0

    def record(
        self, w: Wording, observed: dict[Words, bool], *, accepted: bool
    ) -> None:
        """Count a new combination only after removing the supplied name and final Mass."""
        self.n += 1
        self.name_known += observed[w.name]
        self.description_known += observed[w.description]
        self.full_known += observed[w.full]
        self.body_known += observed[w.body]
        copied = bool(w.body) and effects.contains(w.description, w.body)
        self.supplied += copied
        self.passed += accepted
        novel = accepted and bool(w.body) and not observed[w.body]
        self.passed_new += novel
        if novel and not copied:
            self.passed_join += 1
            self.passed_known_terms += all(observed[(t,)] for t in w.body)
            self.passed_known_description += observed[w.description]


def main() -> None:
    """Search both complete training sources for exact contiguous occurrences."""
    items = list(judgments())
    ends = Counter(s.seat.right for s in seat.read(inputs.WORK / "closed"))
    n = max(ends, key=lambda x: (ends[x], -x))
    with (inputs.index() / "words").open(encoding="utf-8") as stream:
        final = next(line.rstrip("\n") for i, line in enumerate(stream) if i == n)
    tasks = [(g, r, wording(r.item, final)) for g, r in items]
    vocabulary = {seq for _, _, row in tasks for seq in row}
    vocabulary.update((t,) for _, _, row in tasks for t in row.body)
    seen = Seen()
    known = {
        q: seen.prose.contains(q) or seen.description.contains(q)
        for q in sorted(vocabulary)
    }
    counts: dict[tuple[str, str], Tally] = defaultdict(Tally)
    for key, reading, w in tasks:
        counts[(key, reading.item.rule)].record(w, known, accepted=reading.passed())
    with (panel.FOLDER / "seen.tsv").open("w", encoding="ascii", newline="") as stream:
        out = csv.writer(stream, delimiter="\t", lineterminator="\n")
        tags = [f.name for f in fields(Tally)]
        out.writerow(("set", "method", *tags))
        for k, t in sorted(counts.items()):
            out.writerow((*k, *(getattr(t, f) for f in tags)))


if __name__ == "__main__":
    main()
