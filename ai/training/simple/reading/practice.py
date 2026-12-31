"""Test the four anonymous rubrics on invented passages before reading article panels."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading import packets
from ai.training.simple.reading.corpus import DATA, HERE, Key, rank
from ai.training.simple.reading.record import save, tsv

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT = DATA / "rubrics"
PUBLIC = HERE / "ratings" / "practice"
VIEWS = ("flow", "grounding", "visible", "number")
PROSE = (
    (
        "the crown jewels are kept in london .",
        "the crown jewels",
        "are in europe .",
        "end",
        "2P",
        "010",
    ),
    (
        "the capital of france is lyon .",
        "the capital of france",
        "is lyon .",
        "end",
        "2P",
        "100",
    ),
    (
        "maya invented a machine in cusco .",
        "maya",
        "invented a machine in cusco in 2011 .",
        "end",
        "2P",
        "110",
    ),
    (
        "joel was born in 1921 and wrote novels .",
        "joel",
        "wrote novels and was born in 1981 .",
        "end",
        "2P",
        "101",
    ),
    (
        "the bridge was built in 1940 .",
        "the bridge",
        "were built in 1940 .",
        "end",
        "0P",
        "100",
    ),
    (
        "the library contains three thousand books .",
        "the library",
        "was born to two painters .",
        "end",
        "2X",
        "010",
    ),
    ("the depot was closed .", "the depot was", "", "end", "0U", "000"),
    (
        "the airline plans to build an airport .",
        "the airline plans",
        "to",
        "limit",
        "2U",
        "000",
    ),
    (
        "the organisation commenced operations in 2012 .",
        "the organisation",
        "began work in 2012 .",
        "end",
        "2P",
        "100",
    ),
    (
        "ila was born in 1960 and became mayor .",
        "ila",
        "became mayor , founded a bank and was born in 1970 .",
        "end",
        "2P",
        "111",
    ),
)
TOPICS = (
    (
        "the town loren lies beside the glen river on avik island .",
        "loren is the town on avik island by the glen river .",
        "SK",
    ),
    (
        "rita moss is a tennis player with two sons .",
        "arthur grey is a different tennis player at the same club .",
        "DK",
    ),
    ("a watchmaker who lived in milan .", "a watchmaker who visited verona .", "UK"),
    (
        "isra wrote a book about gardens .",
        "the book about gardens by isra is long .",
        "DT",
    ),
    (
        "the bank lends money to builders .",
        "the bank is a steep slope beside a stream .",
        "DN",
    ),
    ("· · · · is a · .", "· · · · was a · .", "UU"),
    (
        "zel is the capital of toya .",
        "toya is a nation with zel as its capital .",
        "DT",
    ),
    ("a maker of violin bows .", "a maker of violin bows .", "UK"),
)
VALUES = (
    (
        "the first person to reach the moon arrived in 1982 .",
        "the first person to reach the moon arrived in ⟦1982⟧ .",
        "S",
    ),
    (
        "the first world war began in 1914 and ended in 1918 .",
        "the first world war began in ⟦1918⟧ .",
        "C",
    ),
    (
        "the second world war ended in □ .",
        "the second world war ended in ⟦1945⟧ .",
        "U",
    ),
    (
        "the stadium opened in 1912 and hosted the cup in 1938 .",
        "the stadium was renovated in ⟦1938⟧ .",
        "U",
    ),
    ("nara was born in 2005 and died in 1970 .", "nara was born in ⟦2005⟧ .", "S"),
    (
        "alp was born in 1981 and bek was born in 1930 .",
        "bek was born in ⟦1981⟧ .",
        "C",
    ),
    (
        "the school admitted its first class in □ . its first students were admitted in 1910 .",
        "the school admitted its first class in ⟦1910⟧ .",
        "S",
    ),
    (
        "the tower was completed in 1988 and opened to visitors in 1989 .",
        "the tower was completed in ⟦1989⟧ .",
        "C",
    ),
    ("the town has a museum .", "the town had ⟦5000⟧ residents .", "U"),
)


class Case(NamedTuple):
    """Supply only the first field to a reader."""

    assignment: packets.Assignment
    expected: str


def examples(view: str) -> Iterator[tuple[packets.Display, str]]:
    """Keep the subjective difference in ease out of the expected flags."""
    if view in {"flow", "grounding"}:
        for source, prefix, text, end, flow, claims in PROSE:
            yield (
                ((prefix, text, end), flow)
                if view == "flow"
                else ((source, prefix, text, end), claims)
            )
    else:
        for first, second, answer in TOPICS if view == "visible" else VALUES:
            yield (first, second), answer


def build(view: str, index: int) -> tuple[str, list[Case]]:
    """Shuffle independently for two fresh readers of each rubric."""
    task = rank("practice", view, index)[:12]
    entries = [
        Case(
            packets.Assignment(
                rank("invented", task, i)[:12], Key("invented", "same", i), (), shown
            ),
            expected,
        )
        for i, (shown, expected) in enumerate(examples(view))
    ]
    return task, sorted(entries, key=lambda q: q.assignment.ticket)


def dispatch() -> None:
    """Provide one rubric and the anonymous synthetic cases for each assignment."""
    for view in VIEWS:
        rubric = "relation" if view == "visible" else view
        for i in range(2):
            task, cases = build(view, i)
            directory = ROOT / task
            save(
                directory / "instructions.md",
                (HERE / (rubric + ".md")).read_text(encoding="utf-8"),
            )
            save(
                directory / "cases.jsonl",
                "".join(q.assignment.encode(packets.VIEWS[view]) for q in cases),
            )
            print(task)


def grade(*, collect: bool) -> None:
    """Compare answers to explicit planned labels without any changes of rubric."""
    rows = []
    for view in VIEWS:
        counts: Counter[int] = Counter()
        answers = {}
        keys = {}
        for i in range(2):
            task, cases = build(view, i)
            destination = PUBLIC / (task + ".tsv")
            source = ROOT / task / "judgments.tsv" if collect else destination
            verdicts = packets.parse(source, view, [q.assignment.ticket for q in cases])
            if collect:
                save(destination, source.read_text(encoding="utf-8"))
            for q in cases:
                index = q.assignment.who.row
                keys[index] = q.expected
                code = "".join(verdicts[q.assignment.ticket])
                counts[index] += code.startswith(q.expected)
                answers[(index, i)] = code
        for item in sorted(keys):
            rows.append(
                (
                    view,
                    item,
                    keys[item],
                    answers[(item, 0)],
                    answers[(item, 1)],
                    counts[item],
                )
            )
        print(
            view, len(keys), sum(counts.values()), sum(n == 2 for n in counts.values())
        )
    save(
        PUBLIC / "checks.tsv",
        tsv("view example expected first second matches", rows),
        verify=not collect,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("dispatch", "collect", "verify"))
    args = cli.parse_args()
    if args.mode == "dispatch":
        dispatch()
    else:
        grade(collect=args.mode == "collect")
