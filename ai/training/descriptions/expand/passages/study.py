"""Read longer continuations, including the original, with their sources hidden."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import fields
from typing import TYPE_CHECKING

from ai.training.descriptions.expand import (
    cycle,
    inputs,
    judge,
    panel,
    readings,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

HERE = inputs.HERE / "passages"
FOLDER = inputs.WORK / "passages"
SOURCE = inputs.WORK / "test" / "8"
ARCHIVE = HERE / "readings.tsv"
METHODS = (
    "plain_once",
    "aligned_once",
    "reciprocal",
    "reciprocal_once",
    "reciprocal_again",
    "author",
)
GROUPS = ("broad", "moved")
SIZE = 48


def sample(
    pool: list[cycle.Question], size: int = SIZE
) -> dict[int, tuple[str, cycle.Question]]:
    """Draw from the two samples without using an author continuation or reader grade."""
    chosen: dict[int, tuple[str, cycle.Question]] = {}
    taken: set[inputs.Words] = set()
    for group in GROUPS:
        cases = (q for q in pool if group in q.groups)
        found = 0
        for question in sorted(
            cases, key=lambda q, g=group: panel.digest(f"long-reader/{g}/{q.n}")
        ):
            if question.p in taken:
                continue
            taken.add(question.p)
            chosen[question.n] = (group, question)
            found += 1
            if found == size:
                break
        if found < size:
            raise ValueError("Too few distinct openings")
    return chosen


def display(
    group: str, question: cycle.Question, article: judge.Article
) -> Iterator[panel.Candidate]:
    """Keep each continuation and stopping decision separate from the hidden source."""
    if question.d != article.d or question.p != article.body[:8]:
        raise ValueError("Incorrect paragraph")
    request = inputs.Request(group + "/" + str(question.n), question.d, question.p)
    for method in METHODS:
        if method == "author":
            text = article.body[8 : 8 + panel.LIMIT]
            status = "limit" if len(text) == panel.LIMIT else "end"
            source = article.number
        else:
            item = question.offers[method]
            text = item.answer.tokens
            status = item.answer.status
            source = min(item.donors, default=-1)
        limit = 6 if method == "reciprocal" else panel.LIMIT
        if len(text) > limit or (len(text) == limit) != (status == "limit"):
            raise ValueError("Incorrect limit")
        yield panel.Candidate(request, method, (*text, f"[{status}]"), source, status)


def controls() -> Iterator[panel.Candidate]:
    """Read the invented calibration passages."""
    with (HERE / "controls.tsv").open(encoding="utf-8") as lines:
        for i, row in enumerate(lines):
            grade, p, d, answer = row.rstrip("\n").split("\t")
            name = "check_" + readings.validate(grade)
            q = inputs.Request(f"control{i}", tuple(d.split()), tuple(p.split()))
            text = tuple(answer.split())
            if len(q.opening) != 8 or text[-1] not in {"[limit]", "[end]"}:
                raise ValueError("Invalid control")
            yield panel.Candidate(q, name, text, -1, text[-1][1:-1])


def candidates() -> list[panel.Candidate]:
    """Add the author's own continuation only after the writers are finished."""
    wanted = sample(list(cycle.questions(SOURCE)))
    entries = [
        item
        for i, article in enumerate(judge.articles("test", 8))
        if i in wanted
        for item in display(*wanted[i], article)
    ]
    if len(entries) != len(wanted) * len(METHODS):
        raise ValueError("Missing continuation")
    entries.extend(controls())
    return entries


def issue(folder: Path, data: list[panel.Candidate]) -> None:
    """Prepare only opaque displays for the readers."""
    packets = panel.distribute(data)
    (folder / "packets").mkdir(exist_ok=True, parents=True)
    (folder / "responses").mkdir(exist_ok=True)
    (folder / "assignment.tsv").write_text(panel.keyfile(data), encoding="utf-8")
    for key, deck in packets.items():
        (folder / "packets" / (key + ".tsv")).write_text(
            panel.show(deck), encoding="utf-8"
        )
    print("readings", sum(map(len, packets.values())), "packets", len(packets))


def flags(r: readings.Reading) -> dict[str, bool]:
    """Keep plausible additions, conflicts and the mechanical digit warning distinct."""
    a, b = r.a, r.b
    known = set(r.item.request.opening + r.item.request.description)
    number = any(w.isdigit() and w not in known for w in r.item.text[:-1])
    natural = a[0] == b[0] == "1"
    added = a[2] == b[2] == "U"
    conflict = "C" in {a[2], b[2]}
    return {
        "pass_all": r.passed(),
        "natural": natural,
        "meaning": a[1] == b[1] == "1",
        "supported": a[2] == b[2] == "S",
        "added": added,
        "conflict": conflict,
        "plausible_extra": natural and added,
        "plausible_conflict": natural and conflict,
        "new_number": number,
        "added_without_number": added and not number,
        "conflict_without_number": conflict and not number,
    }


def report(folder: Path, data: list[panel.Candidate], votes: readings.Votes) -> None:
    """Compute reading agreement, paired differences and control judgments."""
    judged: dict[str, dict[str, readings.Reading]] = defaultdict(dict)
    quality: dict[tuple[str, str], readings.Counts] = defaultdict(readings.Counts)
    unique = set()
    checks = []
    for item in data:
        key = item.request.key
        reading = readings.Reading(item, *votes[item.code()])
        if item.rule.startswith("check_"):
            checks.append((key, item.rule.removeprefix("check_"), reading.a, reading.b))
            continue
        group, _ = key.split("/")
        if item.code() not in unique:
            unique.add(item.code())
            quality[("all", "unique")].add(reading)
        quality[(group, item.rule)].add(reading)
        if item.rule in judged[key]:
            raise ValueError("Repeated method")
        judged[key][item.rule] = reading
    labels = [f.name for f in fields(readings.Counts)]
    readings.write(
        folder,
        "quality",
        "group method " + " ".join(labels),
        ((*k, *(getattr(v, t) for t in labels)) for k, v in sorted(quality.items())),
    )
    readings.write(folder, "checks", "prompt expected one two", checks)
    effects = []
    for group in GROUPS:
        records = [
            {name: flags(table[name]) for name in METHODS}
            for key, table in judged.items()
            if key.startswith(group + "/")
        ]
        for name in METHODS:
            for field in records[0][name]:
                t = Counter(
                    (r[name][field], r["reciprocal_once"][field]) for r in records
                )
                effects.append(
                    (
                        group,
                        name,
                        field,
                        len(records),
                        t[(True, False)],
                        t[(False, True)],
                        t[(True, True)],
                        t[(False, False)],
                    )
                )
    readings.write(
        folder,
        "paired",
        "group method field n only_here only_reciprocal_once both neither",
        effects,
    )


def main() -> None:
    """Assign once, collect once and retain a verifiable reading archive."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("step", choices=("issue", "collect", "score"))
    args = p.parse_args()
    data = candidates()
    if args.step == "issue":
        issue(FOLDER, data)
        return
    archive = (
        readings.package(FOLDER)
        if args.step == "collect"
        else ARCHIVE.read_text(encoding="utf-8")
    )
    ratings = readings.unpack(archive, data, panel.distribute(data))
    if args.step == "collect":
        with ARCHIVE.open("x", encoding="utf-8") as out:
            out.write(archive)
    report(FOLDER, data, ratings)


if __name__ == "__main__":
    main()
