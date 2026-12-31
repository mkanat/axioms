"""Recover independently observed English rows by moving their pieces."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.discover_movements.concordance import Pairs, distant
from ai.training.discover_movements.discovery import MODES, observations, observe
from ai.training.discover_movements.mine import DATA, OUT, read
from ai.training.discover_movements.survey import moved
from ai.training.discover_movements.write import Writer

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.discover_movements.discovery import Movement
    from ai.training.discover_movements.mine import Aligned, Words
    from ai.training.discover_movements.write import Result

type Results = dict[str, Fraction]
type Outcomes = dict[str, Results]
type Cases = dict[str, list[Probe]]

INVERSE = {
    "keep": "keep",
    "replace": "inverse",
    "inverse": "replace",
    "insert": "delete",
    "delete": "insert",
}


class Probe(NamedTuple):
    """A visible source and one or more complete strings accepted for scoring."""

    source: Words
    prefix: Words
    expected: frozenset[Words]
    linked: frozenset[Words]
    others: bool
    unseen: bool


class Proposals(NamedTuple):
    """Store choices separately to permit controls on the same possibilities."""

    query: Probe
    mode: str
    choices: list[Result]


def information(part: str) -> tuple[list[int], list[str], set[tuple[int, int]]]:
    """Keep Tatoeba link and author data out of the position tables."""
    ids = list(
        map(int, (DATA / f"{part}.ids").read_text(encoding="utf-8").splitlines())
    )
    owners = (DATA / f"{part}.owners").read_text(encoding="utf-8").splitlines()
    linked = set()
    with (DATA / f"{part}.links").open(encoding="utf-8") as f:
        for line in f:
            a, b, d, m = map(int, line.split())
            if d or m >= 2:
                linked.add((a, b))
    return ids, owners, linked


class Record(NamedTuple):
    """Labels used only for the selection and breakdown of actual movements."""

    movement: Aligned
    linked: bool
    common: bool
    novel: bool


def crossing(x: Aligned) -> tuple[Words, ...]:
    """Identify the displaced Collections irrespective of orientation."""
    return tuple(sorted(x.pieces[i - 1] for i in moved(x.order)))


def sources(
    part: str, moves: dict[str, Movement], train: dict[str, list[Aligned]]
) -> Cases:
    """Create one request per task and source, with no weighting by multiplicity."""
    pairs = list(read(DATA / f"{part}.txt", OUT / f"{part}.tsv"))
    ids, owners, linked = information(part)
    seen = {k: {crossing(s) for s in items} for k, items in train.items()}
    gold: dict[tuple[str, Words, Words], list[Record]] = defaultdict(list)
    for a, b, x in pairs:
        matched = (min(ids[a], ids[b]), max(ids[a], ids[b])) in linked
        for label, m in observations([x], moves):
            source = m.rows()[0]
            item = Record(
                m,
                matched,
                "CK" in {owners[a], owners[b]},
                crossing(m) not in seen[label],
            )
            gold[(label, source, ())].append(item)
            if label == "insert":
                gold[("complete", source, m.prefix())].append(item)

    cases: Cases = defaultdict(list)
    for (name, source, pref), records in gold.items():
        cases[name].append(
            Probe(
                source,
                pref,
                frozenset(w.movement.rows()[1] for w in records),
                frozenset(w.movement.rows()[1] for w in records if w.linked),
                all(not w.common for w in records),
                all(w.novel for w in records),
            )
        )
    print("pairs", len(pairs))
    print(
        "eligible references",
        {k: sum(len(p.expected) for p in v) for k, v in cases.items()},
    )
    return cases


def counters(proposal: Proposals, table: Pairs, writers: dict[str, Writer]) -> Results:
    """Keep all requests, including those with no valid output."""
    q, label, choices = proposal
    values: Counter[str] = Counter()
    values["n"] = 1
    if not choices:
        return {k: Fraction(v) for k, v in values.items()}

    best = max(choices, key=lambda t: t.aligned)
    width = max(choices, key=lambda t: t.widths)
    direct = max(choices, key=lambda t: (table.score(t.text()), t.widths))
    joint = max(
        choices, key=lambda t: (t.aligned[0], table.score(t.text()), t.aligned[1:])
    )
    opts = {t.text() for t in choices}
    answer = best.text()
    values["offered"] = 1
    values["possible"] = bool(opts & q.expected)
    values["cuts"] = len(choices)
    values["unique"] = len(opts) == 1
    values["best"] = int(answer in q.expected)
    values["width"] = int(width.text() in q.expected)
    values["direct"] = int(direct.text() in q.expected)
    values["joint"] = int(joint.text() in q.expected)
    values["win"] = values["best"] > values["direct"]
    values["loss"] = values["best"] < values["direct"]
    values["both"] = answer == direct.text()
    values["both_right"] = int(answer == direct.text() and answer in q.expected)
    if label in INVERSE:
        back = writers[INVERSE[label]].write(answer)
        check = back is not None and back.rows()[1] == q.source
        values["roundtrip"] = int(check)
        values["roundtrip_right"] = int(check and answer in q.expected)
    result = {k: Fraction(v) for k, v in values.items()}
    result["uniform"] = Fraction(len(opts & q.expected), len(opts))
    return result


def sum_rows(rows: Iterable[Results]) -> Results:
    """Combine equal-weight source outcomes exactly."""
    totals: Results = defaultdict(Fraction)
    for row in rows:
        for k, v in row.items():
            totals[k] += v
    return dict(totals)


def report(data: dict[str, list[Proposals]], writers: dict[str, Writer]) -> Outcomes:
    """Compare each source independently of its known endings."""
    pairs = Pairs(
        t.text() for examples in data.values() for p in examples for t in p.choices
    )
    pairs.read()
    far = distant(
        row
        for examples in data.values()
        for p in examples
        for row in (p.query.source, *p.query.expected)
    )
    counts: Outcomes = {}
    for name, examples in data.items():
        details = [(p.query, counters(p, pairs, writers)) for p in examples]
        for screen, panel in (
            ("all", [v for _, v in details]),
            (
                "multiple",
                [v for _, v in details if not v.get("unique") and v.get("offered")],
            ),
            ("other owners", [v for x, v in details if x.others]),
            ("unseen", [v for x, v in details if x.unseen]),
            ("far", [v for x, v in details if x.source in far and x.expected <= far]),
            (
                "both",
                [
                    v
                    for x, v in details
                    if x.unseen and x.source in far and x.expected <= far
                ],
            ),
            ("linked", [v for x, v in details if x.linked and x.linked == x.expected]),
        ):
            scores = sum_rows(panel)
            if scores:
                counts[f"{name} {screen}"] = scores
                print(
                    name,
                    screen,
                    {k: round(float(v), 2) for k, v in scores.items()},
                    flush=True,
                )
    return counts


def prepare(part: str) -> tuple[dict[str, Writer], Cases]:
    """Select the movements on training before reading held-out text."""
    modes, train = observe()
    writers = {k: Writer(modes[k].rule, train[k]) for k in MODES}
    for k, m in modes.items():
        print(k, m.rule.show().replace("\0", "*"), len(train[k]), writers[k].scores)
    return writers, sources(part, modes, train)


def generate(writers: dict[str, Writer], cases: Cases) -> dict[str, list[Proposals]]:
    """Generate from source and any visible prefix only."""
    data: dict[str, list[Proposals]] = defaultdict(list)
    for name, questions in cases.items():
        mode = "insert" if name == "complete" else name
        w = writers[mode]
        for q in questions:
            data[name].append(Proposals(q, mode, list(w.choices(q.source, q.prefix))))
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("dev", "test"))
    train, panels = prepare(parser.parse_args().part)
    report(generate(train, panels), train)
