"""Save choices made on visible openings before attaching withheld continuations."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.literal.audit import binary
from ai.training.recurrence.interior.clues.elect import (
    RULES,
    contest,
    frequencies,
    openings,
    post,
    winners,
)
from ai.training.recurrence.interior.request import KINDS, WORK
from ai.training.recurrence.ledger import SOURCE, numbers, records
from ai.training.recurrence.structure.collect import Sites

if TYPE_CHECKING:
    from array import array
    from collections.abc import Iterator

    from ai.training.recurrence.interior.clues.elect import Contest
    from ai.training.recurrence.interior.origins import Election
    from ai.training.recurrence.ledger import Seq

HERE = WORK / "clues"
META = (
    "index",
    "row",
    "cut",
    "width",
    "h",
    "size",
    "n",
    "different",
    "present",
    "only_inside",
    "uncommon",
    "new",
    "support",
    "top_offered",
)


class Ballot(NamedTuple):
    """Ranked proposals and diagnostics before the withheld words are supplied."""

    fields: Seq
    ids: Seq
    output: dict[str, Seq]

    def line(self) -> str:
        """Use a single TSV record for every active dispute."""
        return "\t".join(
            [
                *map(str, self.fields),
                " ".join(map(str, self.ids)),
                *(" ".join(map(str, self.output[k])) for k in RULES),
            ]
        )


def ballots(split: str, kind: str) -> Iterator[Ballot]:
    """Retrieve the earlier cue and control decisions."""
    for d in records(HERE / f"{split}.{kind}.votes"):
        yield Ballot(
            tuple(int(d[k]) for k in META),
            numbers(d["sites"]),
            {k: numbers(d[k]) for k in RULES},
        )


def ballot(e: Election, t: Contest, counts: array[int]) -> Ballot:
    """Spell out all position markers after comparing entire proposals."""
    q, d, _ = e
    selected = winners(t, counts)
    for k, j in (("tie", "tie"), ("column", "column_both")):
        if -selected[k].match[-1] != numbers(d[j])[3]:
            raise ValueError((q.number, k, "Earlier vote changed"))
    x = q.visible[: q.width]
    ids = tuple(-selected[k].match[-1] for k in RULES)
    output = {
        k: tuple(v if v >= 0 else x[-1 - v] for v in candidate.answer)
        for k, candidate in selected.items()
    }
    candidate = selected["cue"]
    h = t.h
    w = candidate.answer[h]
    words = {r.answer[h] for r in t.rows}
    hits = words.intersection(t.inner)
    fields = (
        q.number,
        q.row,
        q.cut,
        q.width,
        h,
        len(t.inner),
        len(t.rows),
        len(words),
        len(hits),
        int(w not in t.outside),
        int(counts[w] < 100000),
        int(w not in candidate.inner),
        len(candidate.sites),
        int(any(counts[m] == counts[0] for m in words)),
    )
    return Ballot(fields, ids, output)


def run(split: str, kind: str, s: Sites) -> None:
    """Keep every eligible literal dispute including decisions with no cue."""
    HERE.mkdir(parents=True, exist_ok=True)
    counts = frequencies(binary(SOURCE / "index" / "counts"))
    n = active = present = changed = 0
    stream = openings(s, split) if kind == "prefix" else post(s, split, kind)
    with (HERE / f"{split}.{kind}.votes").open("w", encoding="utf-8") as f:
        print(*META, "sites", *RULES, file=f, sep="\t")
        for e in stream:
            n += 1
            t = contest(s, e)
            if not t.active:
                continue
            active += 1
            b = ballot(e, t, counts)
            present += int(bool(b.fields[8]))
            changed += int(b.output["cue"] != b.output["tie"])
            print(b.line(), file=f)
    print(
        split,
        kind,
        n,
        "ties",
        active,
        "literal contests",
        present,
        "with cue",
        changed,
        "changed",
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    source = Sites()
    for name in KINDS:
        run(args.split, name, source)
