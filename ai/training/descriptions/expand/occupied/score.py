"""Verify the second panel and compare both presentations of the same intended assertion."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, fields
from typing import TYPE_CHECKING

from ai.training.descriptions.expand import inputs, panel, readings
from ai.training.descriptions.expand.occupied import learn, surfaces

if TYPE_CHECKING:
    from pathlib import Path

FILE = inputs.HERE / "occupied" / "readings.tsv"
type Judgments = dict[str, dict[str, readings.Reading]]


def collect(folder: Path) -> str:
    """Check submitted IDs and retain the two independent sets of scores."""
    key = (folder / "assignment.tsv").read_text(encoding="utf-8")
    rows = [f"assignment\t{panel.digest(key)}"]
    for n in surfaces.packet_names():
        questions = (folder / "packets" / f"{n}.tsv").read_text(encoding="utf-8")
        answers = (folder / "responses" / f"{n}.tsv").read_text(encoding="utf-8")
        grades = []
        for prompt, reply in zip(
            questions.splitlines(), answers.splitlines(), strict=True
        ):
            ident, grade = reply.split("\t")
            if ident != prompt.split("\t")[0]:
                raise ValueError((n, ident, "Misaligned response"))
            grades.append(readings.validate(grade))
        rows.append(f"{n}\t{panel.digest(questions)}\t{''.join(grades)}")
    return "\n".join(rows) + "\n"


def unpack(data: list[panel.Candidate], archive: str) -> readings.Votes:
    """Check hashes against the issued cards, then recover one pair of grades per display."""
    decks = surfaces.distribute(data)
    first, *rows = archive.splitlines()
    if first != "assignment\t" + panel.digest(panel.keyfile(data)):
        raise ValueError("Changed proposals")
    votes: dict[str, dict[int, str]] = defaultdict(dict)
    for j, (n, row) in enumerate(zip(surfaces.packet_names(), rows, strict=True)):
        packet, sha, values = row.split("\t")
        deck = decks[n]
        if (
            packet != n
            or sha != panel.digest(panel.show(deck))
            or len(values) != 3 * len(deck)
        ):
            raise ValueError((n, "Altered display"))
        group = j // surfaces.SLOTS
        for i, key in enumerate(deck):
            if group in votes[key]:
                raise ValueError("Duplicate assignment in same group")
            votes[key][group] = readings.validate(values[3 * i : 3 * i + 3])
    if set(votes) != {row.code() for row in data} or any(
        len(pair) != surfaces.PARTS for pair in votes.values()
    ):
        raise ValueError("Missing grades")
    return {k: (pair[0], pair[1]) for k, pair in votes.items()}


@dataclass(slots=True)
class Pairs:
    """One contribution per title for one rule."""

    names: int = 0
    compact: int = 0
    expanded: int = 0
    both: int = 0
    same: int = 0
    same_and_success: int = 0
    recovered: int = 0
    no_link: int = 0
    gains: int = 0
    losses: int = 0
    gained_same: int = 0
    lost_same: int = 0

    def add(self, q: surfaces.Contrast, data: Judgments, method: str) -> None:
        """Keep literal agreement, reader success and agreement on both separate."""
        a = data[q.compact.key][method]
        b = data[q.expanded.key][method]
        same = a.item.text == b.item.text
        both = a.passed() and b.passed()
        inserted = a.item.text[len(q.compact.opening) : -len(q.compact.description) - 1]
        extra = q.expanded.description[: -len(q.compact.description)]
        found = (
            inserted[-len(extra) :] == extra
            if q.compact.key.startswith("N")
            else inserted == extra
        )
        prior = data[q.expanded.key]["both"].passed()
        other = data[q.expanded.key]["same"].passed()
        self.names += 1
        self.compact += a.passed()
        self.expanded += b.passed()
        self.both += both
        self.same += same
        self.same_and_success += same and both
        self.recovered += found
        self.no_link += b.item.text[:-1] == q.expanded.opening + q.expanded.description
        self.gains += b.passed() and not prior
        self.losses += prior and not b.passed()
        self.gained_same += b.passed() and not other
        self.lost_same += other and not b.passed()


def assess(folder: Path, data: list[panel.Candidate], ratings: readings.Votes) -> None:
    """Reveal method names and count controls, agreement and paired changes."""
    state: Judgments = defaultdict(dict)
    unique = set()
    totals: dict[tuple[str, str], readings.Counts] = defaultdict(readings.Counts)
    checks = []
    for item in data:
        code = item.code()
        grade = readings.Reading(item, *ratings[code])
        if item.rule.startswith("check_"):
            checks.append(
                (item.request.key, item.rule.removeprefix("check_"), grade.a, grade.b)
            )
            continue
        if code not in unique:
            unique.add(code)
            totals[("combined", "unique")].add(grade)
        key = item.request.key
        if item.rule in state[key]:
            raise ValueError("Repeated proposal")
        state[key][item.rule] = grade
        form = "compact" if key.endswith("a") else "expanded"
        totals[(form, item.rule)].add(grade)
    counts: dict[tuple[str, str], Pairs] = defaultdict(Pairs)
    for pair in surfaces.prompts():
        for group in ("all", pair.compact.key[0], pair.group):
            for rule in learn.METHODS:
                counts[(group, rule)].add(pair, state, rule)
    readings.write(folder, "checks", "prompt expected one two", checks)
    labels = [f.name for f in fields(readings.Counts)]
    readings.write(
        folder,
        "quality",
        "form method " + " ".join(labels),
        ((*k, *(getattr(v, t) for t in labels)) for k, v in sorted(totals.items())),
    )
    titles = [f.name for f in fields(Pairs)]
    readings.write(
        folder,
        "contrast",
        "set method " + " ".join(titles),
        ((*k, *(getattr(v, t) for t in titles)) for k, v in sorted(counts.items())),
    )


def main() -> None:
    """Collect a new archive once or verify a recorded one."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("collect", "score"))
    args = parser.parse_args()
    folder = surfaces.BASE
    data = list(surfaces.candidates())
    src = (
        collect(folder) if args.mode == "collect" else FILE.read_text(encoding="utf-8")
    )
    votes = unpack(data, src)
    if args.mode == "collect":
        with FILE.open("x", encoding="utf-8") as stream:
            stream.write(src)
    assess(folder, data, votes)


if __name__ == "__main__":
    main()
