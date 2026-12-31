"""Compare reconsidering a heading after observed words or the writer's own words."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.heading.feedback import linked
from ai.training.heading.mirror import Table, combined, decide, following, sources
from ai.training.heading.validation import WORK
from ai.training.heading.writer import LINE, Opening, Writer

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.heading.balance import Case
    from ai.training.heading.writer import Words

METHODS = ("lead", "prior", "self", "edge", "given", "six")


class Answer(NamedTuple):
    """Keep the revised heading, the next inference and support for a second vote."""

    heading: int
    next_line: int
    evidence: bool


def revise(
    w: Writer, t: Table, q: Opening, inputs: dict[str, Words]
) -> dict[str, Answer]:
    """Compare each proposed opening with the original column by the same rule."""
    old = w.direct(q).choose(LINE)
    result = {}
    for name, words in inputs.items():
        rows = sources(t, q, w.origins(words))["paired"]
        h = combined(rows, old, after=False)
        result[name] = Answer(h, following(w, q, h), bool(decide(rows, after=False)))
    return result


def prompts(
    full: TextIO, edge: TextIO, visible: TextIO
) -> Iterator[tuple[str, int, Opening, dict[str, Words]]]:
    """Join the fixed visible inputs. No answer or later proposals enter the reader."""
    entry = next(visible, "")
    for line, alternative in zip(full, edge, strict=True):
        page, cut, q, g = json.loads(line)
        a, b, other = json.loads(alternative)
        if (a, b) != (page, cut):
            raise ValueError("Unequal coverage")
        if not entry:
            continue
        key, i, prompt, body, _ = json.loads(entry)
        if (key, i) != (page, cut):
            continue
        if prompt != q:
            raise ValueError("Different prompt")
        p = Opening(tuple(q[0]), tuple(q[1]), q[2], q[3])
        openings = {
            "lead": p.lead[:3],
            "prior": tuple(g["prior_triple"].split()),
            "self": tuple(g["new_triple"].split()),
            "edge": tuple(other["edge"][1].split()),
            "given": tuple(body[:3]),
            "six": tuple(body),
        }
        yield page, cut, p, openings
        entry = next(visible, "")
    if entry:
        raise ValueError("Omitted prompt")


def write(split: str) -> None:
    """Generate all the revisions before comparing them to any answers."""
    w, t = Writer(), Table()
    with (
        (WORK / f"{split}.jsonl").open(encoding="utf-8") as full,
        (WORK / "edge" / f"{split}.jsonl").open(encoding="utf-8") as edge,
        (WORK / f"mirror.{split}.jsonl").open(encoding="utf-8") as visible,
        (WORK / f"revision.{split}.jsonl").open("w", encoding="utf-8") as out,
    ):
        for page, cut, prompt, words in prompts(full, edge, visible):
            replies = revise(w, t, prompt, words)
            out.write(json.dumps([page, cut, replies], separators=(",", ":")) + "\n")


def changes(w: Writer, record: str, case: Case) -> tuple[dict[str, int], bool]:
    """Count repairs, damage and exact moves on to the next paragraph."""
    t, u, _, replies = case
    page, cut, proposals = json.loads(record)
    if (page, cut) != (t.page, t.cut):
        raise ValueError("Misaligned predictions")
    result = {}
    votes = {k: Answer(*p) for k, p in proposals.items()}
    if (replies["union"].here, replies["union"].via) != votes["six"][:2]:
        raise ValueError("Changed control")
    old = replies["old"]
    before = w.heads[old.here] == t.outcome.line
    next_h = u.outcome.line
    result["n"] = 1
    result["original"] = int(before)
    result["alive"] = int(bool(next_h))
    result["before"] = int(bool(next_h) and w.heads[old.via] == next_h)
    for method in METHODS:
        reply = votes[method]
        right = w.heads[reply.heading] == t.outcome.line
        result[method] = int(right)
        result[method + "_usable"] = int(reply.evidence)
        result[method + "_changed"] = int(reply.heading != old.here)
        result[method + "_repairs"] = int(right and not before)
        result[method + "_damage"] = int(before and not right)
        result[method + "_next"] = int(
            bool(next_h) and w.heads[reply.next_line] == next_h
        )
    return result, votes["self"].evidence and votes["given"].evidence


def tally(split: str) -> None:
    """Keep results with both eligible alignments separate from the whole sample."""
    w = Writer()
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    with (WORK / f"revision.{split}.jsonl").open(encoding="utf-8") as rows:
        for row, case in zip(rows, linked(w, split), strict=True):
            marks, eligible = changes(w, row, case)
            counts["all"].update(marks)
            if eligible:
                counts["both"].update(marks)
            if not case[0].outcome.repeated_span:
                counts["fresh"].update(marks)
    for label, table in counts.items():
        print(label, dict(table))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    opts = parser.parse_args()
    write(opts.split)
    tally(opts.split)
