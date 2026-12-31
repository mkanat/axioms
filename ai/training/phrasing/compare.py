"""Post-hoc check of role sensitivity using a constant set of alternatives."""

from __future__ import annotations

import argparse
from itertools import batched
from typing import TYPE_CHECKING

from ai.training.names.run import SOURCES
from ai.training.phrasing.audit import inventory
from ai.training.phrasing.evidence import Evidence, Match, Support
from ai.training.phrasing.run import ranks
from ai.training.phrasing.score import Trial, tally, trials

if TYPE_CHECKING:
    from ai.training.phrasing.score import Row


def unpack(row: Row) -> Evidence:
    """Recover the observations recorded before the references were available."""
    return Evidence(
        row["answer"],
        int(row["own_row"]),
        int(row["at"]),
        int(row["following"]),
        bool(int(row["back"])),
        Match(*(int(row["words_" + x]) for x in Match._fields)),
        Match(*(int(row[x]) for x in Match._fields)),
        Support(*(int(row[x]) for x in Support._fields)),
    )


def swap(e: Evidence, other: Evidence) -> dict[str, Evidence]:
    """Exchange the origins or the ending with those of a different question."""
    if (e.title, e.own_row, e.at, e.back, e.other.both) != (
        other.title,
        other.own_row,
        other.at,
        other.back,
        other.other.both,
    ):
        raise ValueError("Candidate differs across questions")
    return {
        "joint": e,
        "opposite_cues": other._replace(following=e.following),
        "opposite_end": e._replace(following=other.following),
        "opposite_all": other,
        "ignore_cues": e._replace(
            letters=Match(0, 0, 1000), other=e.other._replace(aligned=0)
        ),
        "ignore_end": e._replace(following=0),
    }


def best(options: list[Evidence]) -> str:
    """Keep ties, including on the supplied two-answer diagnostic."""
    scores = [(ranks(o, o)["joint"], o.title) for o in options]
    high = max(s for s, _ in scores)
    return "|".join(sorted(title for s, title in scores if s == high))


def compare(source: str) -> None:
    """Reproduce the primary decision, then restrict candidates and exchange cues."""
    original = trials(source, "test")
    proposals = inventory(source, "test")
    fixed: list[Trial] = []
    pair: list[Trial] = []
    for block in batched(original, 4):
        if len({t.row["row"] for t in block}) != 1:
            continue
        observations = [
            {k: unpack(v) for k, v in proposals[int(t.row["i"])].items()} for t in block
        ]
        common = set.intersection(*(set(d) for d in observations))
        if not common:
            continue
        requested = {t.question.expected for t in block}
        for j, t in enumerate(block):
            here = observations[j]
            if best(list(here.values())) != t.row["joint"]:
                raise ValueError("Failed to reproduce recorded decision")
            other = observations[(j + 2) % 4]
            controls = [swap(here[x], other[x]) for x in sorted(common)]
            fixed.append(
                Trial(
                    t.question,
                    {k: best([v[k] for v in controls]) for k in controls[0]},
                )
            )
            if requested <= common:
                forced = best([here[x] for x in requested])
                if "|" in forced:
                    forced = ""
                pair.append(Trial(t.question, {"joint": forced}))
    for name in fixed[0].row:
        print("constant inventory", name, dict(tally(fixed, name)))
    if pair:
        print("given both names", dict(tally(pair, "joint")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    compare(parser.parse_args().source)
